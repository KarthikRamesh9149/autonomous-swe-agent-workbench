from datetime import datetime
from typing import Any

from pydantic import BaseModel, EmailStr


class UserCreate(BaseModel):
    email: EmailStr
    password: str
    role: str = "engineer"


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserOut(BaseModel):
    id: str
    email: EmailStr
    role: str

    model_config = {"from_attributes": True}


class RepositoryImport(BaseModel):
    path: str
    name: str | None = None


class RepositoryOut(BaseModel):
    id: str
    name: str
    path: str
    language: str
    framework: str
    test_command: str
    build_command: str
    lint_command: str
    security_commands: list[str]

    model_config = {"from_attributes": True}


class TaskCreate(BaseModel):
    repo_id: str
    title: str
    description: str
    priority: str = "medium"


class TaskUpdate(BaseModel):
    status: str | None = None
    priority: str | None = None


class TaskOut(BaseModel):
    id: str
    repo_id: str
    title: str
    description: str
    status: str
    priority: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class ReviewRequest(BaseModel):
    reviewer_notes: str = ""


class CommandRequest(BaseModel):
    command: str
    dry_run: bool = False


class ApiEnvelope(BaseModel):
    data: Any
