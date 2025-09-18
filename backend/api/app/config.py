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

    # Analysis services
    languagetool_url: str = "http://languagetool:8010"
    lt_language: str = "en-GB"  # <— can be overridden by LT_LANGUAGE

    # Storage (S3-compatible: MinIO dev, R2 prod)
    s3_endpoint: str = "http://minio:9000"
    s3_region: str = "us-east-1"
    s3_access_key: str = "minio"
    s3_secret_key: str = "minio123"
    s3_bucket: str = "seto"

    # Retention
    retention_days: int = 30

    # Web search
    web_search_provider: str = "tavily"
    tavily_api_key: str = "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"
    web_search_max_queries: int = 5
    web_search_results_per_query: int = 3
    web_search_timeout: int = 20

    # AI detection
    ai_detect_enabled: bool = True
    ai_model_name: str = "distilgpt2"
    ai_window_chars: int = 800
    ai_window_stride: int = 400
    ai_ppl_threshold: float = 25.0
    ai_max_chars: int = 120000

    # PII defaults
    pii_default_enabled: bool = False
    pii_max_chars: int = 60000  # cap to protect runtime/memory

    # Bot service auth
    bot_shared_secret: str = ""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
