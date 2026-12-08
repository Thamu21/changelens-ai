"""Validated local configuration; importing this module creates no files."""

from pathlib import Path
from typing import Literal
from urllib.parse import urlsplit

from pydantic import Field, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="CHANGELENS_", env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8", extra="forbid", validate_default=True,
    )

    data_dir: Path = PROJECT_ROOT / "data"
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"
    max_upload_bytes: int = Field(default=10 * 1024 * 1024, ge=1, le=50 * 1024 * 1024)
    max_docx_expanded_bytes: int = Field(default=40 * 1024 * 1024, ge=1, le=100 * 1024 * 1024)
    max_extracted_characters: int = Field(default=1_000_000, ge=1, le=5_000_000)
    max_pdf_pages: int = Field(default=200, ge=1, le=1000)
    embedding_model_dir: Path = PROJECT_ROOT / ".cache/models/all-MiniLM-L6-v2"
    embedding_batch_size: int = Field(default=8, ge=1, le=32)
    embedding_threads: int = Field(default=2, ge=1, le=8)
    chunk_tokens: int = Field(default=400, ge=50, le=500)
    chunk_overlap: int = Field(default=40, ge=0, le=100)
    max_chunks_per_version: int = Field(default=5000, ge=1, le=10000)
    max_comparison_units: int = Field(default=300, ge=1, le=500)
    ollama_url: str = "http://127.0.0.1:11434"
    ollama_model: str = "llama3.2:3b"
    ollama_timeout_seconds: int = Field(default=90, ge=10, le=180)
    ollama_cpu_only: bool = False
    architecture: Literal["baseline", "portfolio_candidate"] = "portfolio_candidate"
    impact_top_k: int = Field(default=3, ge=1, le=5)
    impact_max_changes: int = Field(default=8, ge=1, le=20)
    impact_max_candidates: int = Field(default=12, ge=1, le=30)

    @field_validator("ollama_url")
    @classmethod
    def local_ollama_only(cls, value):
        url = urlsplit(value)
        if url.scheme != "http" or url.hostname not in {"127.0.0.1", "::1"} or url.username or url.password or url.path not in {"", "/"} or url.query or url.fragment:
            raise ValueError("Ollama must use a loopback HTTP endpoint")
        _ = url.port
        return value.rstrip("/")
    cors_origins: list[str] = ["http://localhost:5173", "http://127.0.0.1:5173"]

    @field_validator("data_dir", "embedding_model_dir")
    @classmethod
    def resolve_data_dir(cls, value: Path) -> Path:
        return (PROJECT_ROOT / value.expanduser()).resolve()

    @field_validator("cors_origins")
    @classmethod
    def validate_origins(cls, values: list[str]) -> list[str]:
        for value in values:
            url = urlsplit(value)
            if (url.scheme not in {"http", "https"}
                    or url.hostname not in {"localhost", "127.0.0.1", "::1"}
                    or url.username or url.password or url.path or url.query or url.fragment):
                raise ValueError("CORS origins must be exact localhost HTTP(S) origins")
            _ = url.port  # Reject malformed ports as well.
        return list(dict.fromkeys(values))

    @property
    def database_path(self) -> Path:
        return self.data_dir / "changelens.sqlite3"

    @model_validator(mode="after")
    def valid_chunk_overlap(self):
        if self.chunk_overlap >= self.chunk_tokens:
            raise ValueError("chunk_overlap must be smaller than chunk_tokens")
        return self
