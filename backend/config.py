import os
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    nvidia_api_key: str = ""
    database_url: str = "sqlite:///./currex.db"
    api_refresh_interval_minutes: int = 30
    max_concurrent_nvidia_calls: int = 5
    nvidia_model: str = "meta/llama-3.1-70b-instruct"
    nvidia_fallback_model: str = "mistralai/mistral-large-latest"
    frontend_url: str = "http://localhost:3000"


settings = Settings()


def ensure_env() -> None:
    os.environ.setdefault("NVIDIA_API_KEY", settings.nvidia_api_key)
