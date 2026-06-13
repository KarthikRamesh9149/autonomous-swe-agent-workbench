# FastAPI Todo Buggy

Demo FastAPI app with intentional bugs:
- `PUT /todos/{id}` ignores `completed=true`.
- `DELETE /todos/{id}` succeeds for missing IDs.
- Pagination ignores `limit`.
- Auth middleware accepts malformed bearer tokens.

Run tests with `python -m pytest`.
