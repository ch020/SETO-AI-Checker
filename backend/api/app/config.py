from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_name: str = "SETO AI Checker"
    env: str = "dev"
    api_host: str = "0.0.0.0"
    api_port: int = 8000

    database_url: str = "postgresql+psycopg://postgres:postgres@postgres:5432/seto"
    redis_url: str = "redis://redis:6379/0"

    admin_discord_ids: str = "cha020"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()