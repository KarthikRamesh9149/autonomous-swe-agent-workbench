from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_env: str = "local"
    database_url: str = "sqlite:///./workbench.db"
    redis_url: str = "redis://localhost:6379/0"
    jwt_secret_key: str = "change-me-for-local-development"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 120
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

    @property
    def demo_repos_dir(self) -> Path:
        return self.repo_root / "demo-repos"


@lru_cache
def get_settings() -> Settings:
    return Settings()
