"""
config.py — Application settings loaded from environment variables.
Uses pydantic-settings for type-safe env parsing.
"""

from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    service_port: int = 8001
    max_file_size_mb: int = 20
    storage_input_dir: str = "storage/input"
    storage_output_dir: str = "storage/output"
    libreoffice_binary: str = "soffice"
    conversion_timeout_seconds: int = 60


    @property
    def max_file_size_bytes(self) -> int:
        return self.max_file_size_mb * 1024 * 1024

    @property
    def input_dir_path(self) -> Path:
        return Path(self.storage_input_dir)

    @property
    def output_dir_path(self) -> Path:
        return Path(self.storage_output_dir)


# Singleton — import this throughout the app
settings = Settings()
