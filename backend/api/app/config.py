from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_name: str = "SETO AI Checker"
    env: str = "dev"
    api_host: str = "0.0.0.0"
    api_port: int = 8000

    database_url: str = "postgresql+psycopg2://postgres:postgres@postgres:5432/seto"
    redis_url: str = "redis://redis:6379/0"

    # Discord OAuth
    discord_client_id: str = "1368622711596646400"
    discord_client_secret: str = "e-XQj7135CFoxhU3gj0Z1by6UVnvOVXQ"
    discord_redirect_uri: str = "http://localhost:8000/auth/discord/callback"

    # Sessions
    session_secret: str = "change_me"

    # Admin
    admin_discord_ids: str = "cha020"

    # Stripe
    stripe_public_key: str = ""
    stripe_secret_key: str = ""
    stripe_webhook_secret: str = ""

    # URLs
    base_url: str = "http://localhost:8000"
    frontend_base_url: str = "http://localhost:5173"

    # Storage (S3-compatible: MinIO dev, R2 prod)
    s3_endpoint: str = "http://minio:9000"
    s3_region: str = "us-east-1"
    s3_access_key: str = "minio"
    s3_secret_key: str = "minio123"
    s3_bucket: str = "seto"

    # Retention
    retention_days: int = 30

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
