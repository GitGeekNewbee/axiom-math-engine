"""Application configuration and mathematical/routing constants."""

from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Centralized settings loaded from environment variables or .env file."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Database
    database_url: str = "postgresql+asyncpg://postgres:postgres@localhost:54322/postgres"
    db_pool_size: int = 10
    db_max_overflow: int = 20

    # Authentication
    jwt_secret_key: str = "dev-secret-change-in-prod-minimum-32-bytes"
    jwt_algorithm: str = "HS256"

    # SymPy Worker Pool & Input Complexity Guards
    sympy_worker_count: int = 2
    sympy_timeout_ms: int = 100
    max_input_length: int = 128
    max_ast_depth: int = 12
    max_exponent_abs: int = 20

    # FIRe / FSRS Memory Scheduling Parameters
    fire_decay_gamma: float = 0.5
    fire_max_hops: int = 3
    fire_damping_alpha: float = 0.35
    fire_min_elapsed_hours: int = 24
    fsrs_retention_threshold: float = 0.90
    placement_initial_stability_days: float = 14.0

    # Multi-Strand Diagnostic Placement Parameters
    placement_max_questions: int = 24
    placement_certainty_high: float = 0.90
    placement_certainty_low: float = 0.10

    # CAPS Curriculum Seed Directory
    curriculum_data_dir: Path = Path(".")

    # Comma-separated extra CORS origins for production/staging deployments
    cors_allowed_origins: str = ""


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return cached singleton application settings."""
    return Settings()
