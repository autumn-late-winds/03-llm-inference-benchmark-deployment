from functools import lru_cache
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    backend_host: str = "0.0.0.0"
    backend_port: int = 8000
    frontend_port: int = 3000
    openai_compatible_base_url: str = "http://mock-openai:8001/v1"
    openai_compatible_api_key: str = "EMPTY"
    default_model: str = "Qwen/Qwen3-8B-Instruct"
    results_dir: Path = Path("./results")
    reports_dir: Path = Path("./reports")
    enable_gpu_monitor: bool = False
    cloud_gpu_hourly_cost_usd: float = 1.50
    local_dashboard_mode: bool = True
    dashboard_api_key: str = ""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    settings = Settings()
    settings.results_dir.mkdir(parents=True, exist_ok=True)
    settings.reports_dir.mkdir(parents=True, exist_ok=True)
    return settings
