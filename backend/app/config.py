from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # Database
    database_url: str = "postgresql+asyncpg://pee:pee@localhost:5432/pee"

    # Redis
    redis_url: str = "redis://localhost:6379/0"

    # Anthropic
    anthropic_api_key: str

    # eBay
    ebay_app_id: str = ""

    # Amazon SP-API
    amazon_sp_refresh_token: str = ""
    amazon_sp_lwa_app_id: str = ""
    amazon_sp_lwa_client_secret: str = ""
    amazon_sp_aws_access_key: str = ""
    amazon_sp_aws_secret_key: str = ""
    amazon_sp_role_arn: str = ""
    amazon_sp_region: str = "us-east-1"
    amazon_sp_marketplace_id: str = "ATVPDKIKX0DER"

    # Admin
    admin_api_key: str = "change-me-in-production"

    # App
    environment: str = "development"
    log_level: str = "INFO"
    cors_origins: list[str] = ["http://localhost:5173"]

    # LLM provider
    llm_provider: str = "anthropic"        # "anthropic" | "ollama"
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "llama3.2"

    # Sentry
    sentry_dsn: str = ""


settings = Settings()
