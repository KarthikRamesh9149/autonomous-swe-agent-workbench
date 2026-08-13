from functools import lru_cache
from pathlib import Path

from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_env: str = "local"
    database_url: str = "sqlite:///./workbench.db"
    redis_url: str = "redis://localhost:6379/0"
    jwt_secret_key: str
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 120
    session_cookie_name: str = "workbench_session"
    session_cookie_secure: bool = False
    enable_demo_seed: bool = False
    demo_seed_password: str = ""
    cors_origins: str = "http://localhost:3000"
    ai_provider: str = "openai"
    openai_api_key: str = ""
    openai_model: str = "gpt-5-mini"
    openai_small_model: str = "gpt-5-nano"
    openai_reasoning_model: str = "gpt-5"
    openai_review_model: str = "gpt-5-mini"
    openai_temperature: float = 0
    openai_max_output_tokens: int = 3000
    max_repair_loops: int = 3
    max_files_per_context: int = 8
    max_context_chars: int = 32000
    max_patch_lines: int = 400
    sandbox_timeout_seconds: int = 25
    sandbox_max_output_bytes: int = 12000
    mock_ai_latency_ms: int = 25
    enable_openai_smoke: bool = False
    repo_root: Path = Field(default_factory=lambda: Path(__file__).resolve().parents[3])

    model_config = SettingsConfigDict(
        env_file=(".env", "../.env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @model_validator(mode="after")
    def validate_security_settings(self) -> "Settings":
        if len(self.jwt_secret_key) < 32:
            raise ValueError("JWT_SECRET_KEY must contain at least 32 characters")
        if self.jwt_algorithm != "HS256":
            raise ValueError("JWT_ALGORITHM must be HS256")
        if self.enable_demo_seed and self.app_env.lower() != "local":
            raise ValueError("ENABLE_DEMO_SEED is only permitted when APP_ENV=local")
        if self.enable_demo_seed and len(self.demo_seed_password) < 12:
            raise ValueError("DEMO_SEED_PASSWORD must contain at least 12 characters")
        if self.app_env.lower() != "local" and not self.session_cookie_secure:
            raise ValueError("SESSION_COOKIE_SECURE must be enabled outside local development")
        origins = {origin.strip() for origin in self.cors_origins.split(",")}
        if "*" in origins:
            raise ValueError("CORS_ORIGINS cannot contain a wildcard when cookies are enabled")
        return self

    @property
    def demo_repos_dir(self) -> Path:
        return self.repo_root / "demo-repos"


@lru_cache
def get_settings() -> Settings:
    return Settings()
