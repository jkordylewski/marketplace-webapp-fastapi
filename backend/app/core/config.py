from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql+psycopg://marketplace:marketplace@localhost:5433/marketplace"

    @field_validator("database_url")
    @classmethod
    def _use_psycopg3_driver(cls, value: str) -> str:
        # Managed Postgres providers (Fly's `mpg attach` included) hand out a
        # plain "postgresql://" URL, which SQLAlchemy loads with psycopg2 by
        # default -- not installed here, since the app uses psycopg3.
        if value.startswith("postgresql://"):
            return value.replace("postgresql://", "postgresql+psycopg://", 1)
        return value
    jwt_secret_key: str = "dev-secret-change-me"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60
    cors_origins: list[str] = ["http://localhost:5173"]
    # False in dev (plain http://localhost); set true in production so the
    # auth cookie is only ever sent over https.
    cookie_secure: bool = False

    # Cloudflare R2 (S3-compatible object storage) for listing images.
    r2_account_id: str = ""
    r2_access_key_id: str = ""
    r2_secret_access_key: str = ""
    r2_bucket_name: str = ""
    # Base URL images are served from -- the bucket's r2.dev subdomain in
    # dev, or a custom domain in production. Not the same as the S3 API
    # endpoint used to upload/delete, which is derived from the account id.
    r2_public_url: str = ""

    # Sentry (error tracking). Blank DSN disables it entirely -- fine for
    # local dev and required for tests, which shouldn't report anywhere.
    sentry_dsn: str = ""
    environment: str = "development"


settings = Settings()
