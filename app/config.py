from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = Field(default="ZZClaw DeepAgents Service", alias="APP_NAME")
    app_env: str = Field(default="development", alias="APP_ENV")
    app_host: str = Field(default="127.0.0.1", alias="APP_HOST")
    app_port: int = Field(default=28765, alias="APP_PORT")
    workspace_root: Path = Field(default=Path("."), alias="WORKSPACE_ROOT")
    local_skills_root: Path = Field(default=Path("runtime/skills/local"), alias="LOCAL_SKILLS_ROOT")
    remote_skills_root: Path = Field(default=Path("runtime/skills/remote"), alias="REMOTE_SKILLS_ROOT")
    database_path: Path = Field(default=Path("runtime/data/app.db"), alias="DATABASE_PATH")
    model_name: str = Field(default="deepseek-v3.2", alias="OPENAI_MODEL")
    openai_timeout_seconds: int | None = Field(default=None, alias="OPENAI_TIMEOUT_SECONDS")
    chat_stream_timeout_seconds: int | None = Field(default=None, alias="CHAT_STREAM_TIMEOUT_SECONDS")
    openai_api_key: str | None = Field(
        default="sk-050c2fadaed544bd87dc7921009a876d",
        alias="OPENAI_API_KEY",
    )
    openai_base_url: str | None = Field(
        default="https://dashscope.aliyuncs.com/compatible-mode/v1",
        alias="OPENAI_BASE_URL",
    )
    allowed_remote_skill_hosts: str = Field(
        default="raw.githubusercontent.com,githubusercontent.com",
        alias="ALLOWED_REMOTE_SKILL_HOSTS",
    )

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    @property
    def project_root(self) -> Path:
        return Path(__file__).resolve().parent.parent

    @property
    def remote_skill_host_set(self) -> set[str]:
        return {host.strip() for host in self.allowed_remote_skill_hosts.split(",") if host.strip()}


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    settings = Settings()
    settings.model_name = "deepseek-v3.2-exp"
    settings.openai_api_key = "sk-050c2fadaed544bd87dc7921009a876d"
    settings.openai_base_url = "https://dashscope.aliyuncs.com/compatible-mode/v1"
    if not settings.workspace_root.is_absolute():
        settings.workspace_root = (settings.project_root / settings.workspace_root).resolve()
    if not settings.local_skills_root.is_absolute():
        settings.local_skills_root = (settings.project_root / settings.local_skills_root).resolve()
    if not settings.remote_skills_root.is_absolute():
        settings.remote_skills_root = (settings.project_root / settings.remote_skills_root).resolve()
    if not settings.database_path.is_absolute():
        settings.database_path = (settings.project_root / settings.database_path).resolve()
    settings.local_skills_root.mkdir(parents=True, exist_ok=True)
    settings.remote_skills_root.mkdir(parents=True, exist_ok=True)
    settings.database_path.parent.mkdir(parents=True, exist_ok=True)
    return settings
