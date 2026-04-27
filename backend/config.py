from pydantic_settings import BaseSettings
from pydantic import field_validator, ConfigDict
from typing import Optional

class Settings(BaseSettings):
    model_config = ConfigDict(env_file=".env", case_sensitive=False)

    # API Keys
    anthropic_api_key: str
    pinecone_api_key: str
    pinecone_environment: str
    supabase_url: str
    supabase_key: str
    stripe_secret_key: str
    stripe_publishable_key: str

    # JWT - secret_key is now required, no default
    secret_key: str  # Required - must be set in environment
    algorithm: str = "HS256"
    access_token_expire_days: int = 7
    refresh_token_expire_days: int = 30

    # CORS
    cors_allowed_origins: str = "http://localhost:3000,http://localhost:8000"

    # Database
    database_url: Optional[str] = None

    # Environment
    environment: str = "development"
    debug: bool = False  # Safer default - debug should be explicitly enabled

    @field_validator('anthropic_api_key', 'pinecone_api_key', 'supabase_url', 'supabase_key')
    @classmethod
    def validate_required_api_keys(cls, v, info):
        """Validate that required API keys are set and not placeholders"""
        if not v or v.startswith('xxx') or v.startswith('sk-...') or v.startswith('eyJ'):
            field_name = info.field_name if hasattr(info, 'field_name') else 'field'
            raise ValueError(f'{field_name} must be set and valid (not a placeholder)')
        return v

    @field_validator('debug')
    @classmethod
    def validate_debug_in_prod(cls, v, info):
        """Ensure debug mode is not enabled in production"""
        data = info.data if hasattr(info, 'data') else {}
        if v and data.get('environment') == 'production':
            raise ValueError('debug must be False in production')
        return v

    @field_validator('cors_allowed_origins')
    @classmethod
    def validate_cors_origins(cls, v):
        """Validate CORS origins format"""
        if not v or v == "*":
            raise ValueError('cors_allowed_origins must be a comma-separated list of URLs, not "*"')
        origins = v.split(',')
        for origin in origins:
            origin = origin.strip()
            if not origin.startswith(('http://', 'https://')):
                raise ValueError(f'Invalid origin URL: {origin}. Must start with http:// or https://')
        return v

settings = Settings()
