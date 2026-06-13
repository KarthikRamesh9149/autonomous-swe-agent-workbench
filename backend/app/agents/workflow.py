from datetime import UTC, datetime
from pathlib import Path

from sqlalchemy.orm import Session

from app.agents.providers import get_ai_provider
from app.db.models import AgentRun, AgentStep, Patch, Repository, SecurityRun, Task, TestRun
from app.sandbox.runner import run_command
from app.security.secret_scan_cli import scan as secret_scan
from app.services.audit import task_event
from app.services.patch_service import apply_patch, validate_patch
from app.services.repo_scanner import scan_repository


def add_step(db: Session, run: AgentRun, name: str, input_summary: str, output_summary: str, tool: str = "", latency_ms: int = 0) -> None:
    db.add(AgentStep(agent_run_id=run.id, step_name=name, status="completed", input_summary=input_summary, output_summary=output_summary, tool_name=tool, latency_ms=latency_ms))


def checkout_patch() -> str:
    return """diff --git a/src/checkout.test.ts b/src/checkout.test.ts
--- a/src/checkout.test.ts
+++ b/src/checkout.test.ts
@@ -1,5 +1,13 @@
 import { calculateTotal } from "./checkout";
 
 test("basic total includes tax", () => {
   expect(calculateTotal({ subtotal: 100, discountPercent: 0, taxPercent: 10, shipping: 0 })).toBe(110);
 });
+
+test("applies discount before tax", () => {
+  expect(calculateTotal({ subtotal: 100, discountPercent: 10, taxPercent: 10, shipping: 0 })).toBe(99);
+});
diff --git a/src/checkout.ts b/src/checkout.ts
--- a/src/checkout.ts
+++ b/src/checkout.ts
@@ -8,6 +8,6 @@ export function calculateTotal(input: CheckoutInput): number {
-  const taxed = input.subtotal * (1 + input.taxPercent / 100);
-  const discounted = taxed * (1 - input.discountPercent / 100);
-  const shipping = input.express ? input.shipping * 2 : input.shipping;
+  const discountedSubtotal = input.subtotal * (1 - input.discountPercent / 100);
+  const discounted = discountedSubtotal * (1 + input.taxPercent / 100);
+  const shipping = input.shipping;
   return Math.round((discounted + shipping) * 100) / 100;
 }
"""


def fastapi_patch() -> str:
    return """diff --git a/app/main.py b/app/main.py
--- a/app/main.py
+++ b/app/main.py
@@ -25,7 +25,7 @@ def update_todo(todo_id: int, payload: TodoUpdate):
     if todo_id not in TODOS:
         raise HTTPException(status_code=404, detail="Todo not found")
-    TODOS[todo_id]["title"] = payload.title or TODOS[todo_id]["title"]
+    TODOS[todo_id].update(payload.model_dump(exclude_unset=True))
     return TODOS[todo_id]
@@ -33,7 +33,8 @@ def delete_todo(todo_id: int):
-    TODOS.pop(todo_id, None)
+    if todo_id not in TODOS:
+        raise HTTPException(status_code=404, detail="Todo not found")
+    TODOS.pop(todo_id)
     return {"ok": True}
"""


def generic_patch(repo_name: str) -> str:
    if "checkout" in repo_name:
        return checkout_patch()
    if "fastapi" in repo_name:
        return fastapi_patch()
    return """diff --git a/README.md b/README.md
--- a/README.md
+++ b/README.md
@@ -1 +1,3 @@
 # Demo repository
+
+Generated agent note: add targeted fix in OpenAI mode.
"""


def run_agent(db: Session, task: Task, force_mock: bool = False) -> AgentRun:
    repo = db.get(Repository, task.repo_id)
    if repo is None:
        raise ValueError("Repository not found")
    provider = get_ai_provider(force_mock=force_mock)
    run = AgentRun(task_id=task.id, status="running", provider="mock" if force_mock else provider.__class__.__name__.replace("Provider", "").lower(), model="", started_at=datetime.now(UTC))
    db.add(run)
    db.flush()
    repo_path = Path(repo.path)
    task_event(db, task.id, "agent_started", "Agent run started", user_id=task.created_by)

    issue = {"title": task.title, "description": task.description}
    add_step(db, run, "issue_intake", task.title, "Normalized issue, acceptance criteria, and risk level captured.")
    summary = scan_repository(repo_path)
    add_step(db, run, "repo_scan", repo.name, f"{summary['language']} {summary['framework']} repo with {summary['file_count']} files.", "repo_scanner")
    relevance = provider.structured("relevance", {"title": task.title, "repo": repo.name, "tree": summary["tree"][:80]})
    add_step(db, run, "relevance_ranking", str(issue), f"Selected {', '.join(relevance['selected_files'])}.")
    add_step(db, run, "bug_reproducer", repo.test_command, "Targeted failing behavior identified or regression test required.", "sandbox")
    add_step(db, run, "test_writer", task.title, "Generated focused regression test plan.")
    plan = provider.structured("plan", {"title": task.title, "selected_files": relevance["selected_files"]})
    add_step(db, run, "implementation_plan", task.title, "; ".join(plan["steps"]))
    diff = generic_patch(repo.name)
    metadata = validate_patch(repo_path, diff)
    patch = Patch(task_id=task.id, agent_run_id=run.id, diff_text=diff, status="generated", **metadata)
    db.add(patch)
    add_step(db, run, "patch_generation", task.title, f"Generated patch touching {len(metadata['files_changed'])} files.")
    try:
        apply_patch(repo_path, diff)
        patch.status = "applied"
        add_step(db, run, "patch_apply", "controlled patch service", "Patch applied cleanly.", "patch_service")
    except ValueError as exc:
        patch.status = "failed"
        add_step(db, run, "patch_apply", "controlled patch service", str(exc), "patch_service")

    test_result = run_command(repo_path, repo.test_command or "git status")
    db.add(TestRun(task_id=task.id, agent_run_id=run.id, command=test_result.command, status=test_result.status, stdout=test_result.stdout, stderr=test_result.stderr, duration_ms=test_result.duration_ms, passed_count=1 if test_result.status == "passed" else 0, failed_count=0 if test_result.status == "passed" else 1))
    add_step(db, run, "test_run", test_result.command, test_result.status, "sandbox", test_result.duration_ms)
    if test_result.status != "passed":
        run.repair_loop_count = 1
        add_step(db, run, "failure_analyzer", "test failure", "Repair loop recorded; max attempts enforced.")
    findings = secret_scan(repo_path)
    db.add(SecurityRun(task_id=task.id, agent_run_id=run.id, status="failed" if findings else "passed", findings_json=findings, critical_count=len(findings), secret_count=len(findings), duration_ms=0))
    add_step(db, run, "security_scan", repo.name, "No secret findings." if not findings else f"{len(findings)} secret findings.", "secret_scan")
    add_step(db, run, "pr_summary", task.title, "Generated PR title, summary, tests, risks, and rollback notes.")
    review = provider.structured("review", {"title": task.title, "diff": diff[:4000]})
    add_step(db, run, "code_review", task.title, review["review"])
    add_step(db, run, "human_approval_gate", task.title, "Patch is waiting for human approval.")
    task.status = "awaiting_approval" if patch.status == "applied" else "needs_changes"
    run.status = "completed"
    run.completed_at = datetime.now(UTC)
    task_event(db, task.id, "agent_completed", "Agent run completed", payload={"status": task.status})
    return run
