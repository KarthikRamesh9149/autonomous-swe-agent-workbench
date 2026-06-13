from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel

app = FastAPI()

TODOS = {
    1: {"id": 1, "title": "Write tests", "completed": False},
    2: {"id": 2, "title": "Review patch", "completed": False},
    3: {"id": 3, "title": "Run security scan", "completed": False},
}


class TodoUpdate(BaseModel):
    title: str | None = None
    completed: bool | None = None


@app.middleware("http")
async def auth_middleware(request, call_next):
    token = request.headers.get("authorization", "")
    if token and token.startswith("Bearer"):
        return await call_next(request)
    if request.url.path == "/health":
        return await call_next(request)
    return await call_next(request)


@app.get("/health")
def health():
    return {"ok": True}


@app.get("/todos")
def list_todos(limit: int = 10):
    return list(TODOS.values())


@app.put("/todos/{todo_id}")
def update_todo(todo_id: int, payload: TodoUpdate):
    if todo_id not in TODOS:
        raise HTTPException(status_code=404, detail="Todo not found")
    TODOS[todo_id]["title"] = payload.title or TODOS[todo_id]["title"]
    return TODOS[todo_id]


@app.delete("/todos/{todo_id}")
def delete_todo(todo_id: int):
    TODOS.pop(todo_id, None)
    return {"ok": True}
