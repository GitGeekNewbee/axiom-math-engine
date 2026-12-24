"""Application configuration and mathematical/routing constants."""

from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

DEFAULT_DEV_JWT_SECRET = "dev-secret-change-in-prod-minimum-32-bytes"


class Settings(BaseSettings):
    """Centralized settings loaded from environment variables or .env file."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Environment & Fail-Closed Security Toggles
    app_env: str = "development"  # "development" | "staging" | "production"
    require_auth: bool | None = None
    enable_inspector_endpoints: bool | None = None
    enable_dev_routes: bool | None = None

    # Database
    database_url: str = "postgresql+asyncpg://postgres:postgres@localhost:54322/postgres"
    db_pool_size: int = 10
    db_max_overflow: int = 20

    # Authentication & Google Workspace OIDC
    jwt_secret_key: str = DEFAULT_DEV_JWT_SECRET
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 720
    jwt_remember_me_expire_minutes: int = 20160  # 14 days
    google_oauth_client_id: str = ""
    allowed_email_domain: str = "harvestschools.org.za"
    teacher_emails: str = ""
    default_enrolled_grade: int = 9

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

    @property
    def effective_require_auth(self) -> bool:
        """Fail closed to True in production; default False in non-production unless overridden."""
        if self.require_auth is not None:
            return self.require_auth
        return self.app_env.strip().lower() == "production"

    @property
    def effective_enable_inspector_endpoints(self) -> bool:
        """Fail closed to False in production; default True in non-production unless overridden."""
        if self.enable_inspector_endpoints is not None:
            return self.enable_inspector_endpoints
        return self.app_env.strip().lower() != "production"

    @property
    def effective_enable_dev_routes(self) -> bool:
        """Fail closed to False in production; default True in non-production unless overridden."""
        if self.enable_dev_routes is not None:
            return self.enable_dev_routes
        return self.app_env.strip().lower() != "production"

    @property
    def teacher_email_set(self) -> set[str]:
        """Return normalized lowercase set of configured teacher emails."""
        return {
            email.strip().lower()
            for email in self.teacher_emails.split(",")
            if email.strip()
        }

    def validate_runtime_security(self) -> None:
        """Enforce fail-closed startup secret and CORS requirements when running in production."""
        if self.app_env.strip().lower() == "production":
            secret = (self.jwt_secret_key or "").strip()
            if not secret or len(secret) < 32 or secret == DEFAULT_DEV_JWT_SECRET:
                raise RuntimeError(
                    "JWT_SECRET_KEY must be set to a non-default secret of at least 32 characters "
                    "when APP_ENV=production."
                )
            origins = [
                origin.strip()
                for origin in (self.cors_allowed_origins or "").split(",")
                if origin.strip()
            ]
            if not origins or any(origin == "*" for origin in origins):
                raise RuntimeError(
                    "CORS_ALLOWED_ORIGINS must be set to explicit non-wildcard origin(s) "
                    "when APP_ENV=production."
                )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return cached singleton application settings."""
    return Settings()
