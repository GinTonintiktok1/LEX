from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    # API Keys
    anthropic_api_key: str
    pinecone_api_key: str
    pinecone_environment: str
    supabase_url: str
    supabase_key: str
    stripe_secret_key: str
    stripe_publishable_key: str

    # JWT
    secret_key: str = "dev-secret-change-in-prod"
    algorithm: str = "HS256"
    access_token_expire_days: int = 7
    refresh_token_expire_days: int = 30

    # Database
    database_url: Optional[str] = None

    # Environment
    environment: str = "development"
    debug: bool = True

    class Config:
        env_file = ".env"
        case_sensitive = False

settings = Settings()
