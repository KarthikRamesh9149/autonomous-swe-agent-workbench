ROLE_PERMISSIONS: dict[str, set[str]] = {
    "admin": {
        "repo:import", "task:create", "task:update", "agent:run", "test:run", "security:run",
        "review:decide", "audit:view", "metrics:view", "eval:run", "patch:export",
    },
    "engineer": {"repo:import", "task:create", "task:update", "agent:run", "test:run", "security:run", "patch:export"},
    "reviewer": {"review:decide", "patch:export"},
    "viewer": set(),
}


def has_permission(role: str, permission: str) -> bool:
    return permission in ROLE_PERMISSIONS.get(role, set())
