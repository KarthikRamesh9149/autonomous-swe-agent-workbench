from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException

from app.api.deps import CurrentUser, Db, require_permission
from app.db.models import FileSnapshot, Repository
from app.schemas.api import RepositoryImport, RepositoryOut
from app.services.audit import audit
from app.services.repo_scanner import build_tree, safe_file_content, scan_repository

router = APIRouter(prefix="/repositories", tags=["repositories"])


@router.get("", response_model=list[RepositoryOut])
def list_repositories(db: Db, _: CurrentUser) -> list[Repository]:
    return db.query(Repository).order_by(Repository.name).all()


@router.post("/import-local", response_model=RepositoryOut)
def import_local(payload: RepositoryImport, db: Db, user=Depends(require_permission("repo:import"))) -> Repository:
    path = Path(payload.path).resolve()
    if not path.is_dir():
        raise HTTPException(status_code=400, detail="Repository path must be a directory")
    name = payload.name or path.name
    repo = db.query(Repository).filter_by(name=name).first()
    summary = scan_repository(path)
    if repo is None:
        repo = Repository(name=name, path=str(path), language=summary["language"], framework=summary["framework"])
        db.add(repo)
    repo.path = str(path)
    repo.test_command = summary["test_command"]
    repo.build_command = summary["build_command"]
    repo.lint_command = summary["lint_command"]
    repo.security_commands = summary["security_commands"]
    db.flush()
    for snap in summary["snapshots"]:
        db.add(FileSnapshot(repo_id=repo.id, **snap))
    audit(db, user.id, "repo.import", "repository", repo.id, {"path": str(path)})
    db.commit()
    db.refresh(repo)
    return repo


@router.get("/{repo_id}", response_model=RepositoryOut)
def get_repository(repo_id: str, db: Db, _: CurrentUser) -> Repository:
    repo = db.get(Repository, repo_id)
    if repo is None:
        raise HTTPException(status_code=404, detail="Repository not found")
    return repo


@router.get("/{repo_id}/tree")
def get_tree(repo_id: str, db: Db, _: CurrentUser) -> dict:
    repo = db.get(Repository, repo_id)
    if repo is None:
        raise HTTPException(status_code=404, detail="Repository not found")
    return {"tree": build_tree(Path(repo.path))}


@router.get("/{repo_id}/files")
def list_files(repo_id: str, db: Db, _: CurrentUser) -> dict:
    rows = db.query(FileSnapshot).filter_by(repo_id=repo_id).order_by(FileSnapshot.file_path).all()
    return {"files": [{"path": row.file_path, "language": row.language, "size": row.size_bytes, "hash": row.content_hash} for row in rows]}


@router.get("/{repo_id}/files/content")
def get_file_content(repo_id: str, path: str, db: Db, _: CurrentUser) -> dict:
    repo = db.get(Repository, repo_id)
    if repo is None:
        raise HTTPException(status_code=404, detail="Repository not found")
    try:
        return {"path": path, "content": safe_file_content(Path(repo.path), path)}
    except (ValueError, FileNotFoundError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/{repo_id}/reset-demo")
def reset_demo(repo_id: str, db: Db, user=Depends(require_permission("repo:import"))) -> dict:
    repo = db.get(Repository, repo_id)
    if repo is None:
        raise HTTPException(status_code=404, detail="Repository not found")
    audit(db, user.id, "repo.reset_demo", "repository", repo.id)
    db.commit()
    return {"status": "reset_requested", "repo": repo.name}
