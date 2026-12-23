from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql+psycopg://marketplace:marketplace@localhost:5433/marketplace"
    jwt_secret_key: str = "dev-secret-change-me"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60
    cors_origins: list[str] = ["http://localhost:5173"]
    # False in dev (plain http://localhost); set true in production so the
    # auth cookie is only ever sent over https.
    cookie_secure: bool = False


settings = Settings()
