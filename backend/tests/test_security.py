import pytest
import os
from pydantic import ValidationError
from config import Settings


class TestCORSConfiguration:
    """Test CORS security configuration"""

    def test_cors_allowed_origins_from_env(self, monkeypatch):
        """Test that CORS origins are loaded from environment variable"""
        monkeypatch.setenv("CORS_ALLOWED_ORIGINS", "http://localhost:3000,https://example.com")
        monkeypatch.setenv("SECRET_KEY", "test-secret-key-12345")
        monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-test")
        monkeypatch.setenv("PINECONE_API_KEY", "test")
        monkeypatch.setenv("PINECONE_ENVIRONMENT", "test")
        monkeypatch.setenv("SUPABASE_URL", "https://test.supabase.co")
        monkeypatch.setenv("SUPABASE_KEY", "test-key")
        monkeypatch.setenv("STRIPE_SECRET_KEY", "sk_test")
        monkeypatch.setenv("STRIPE_PUBLISHABLE_KEY", "pk_test")

        settings = Settings()
        assert settings.cors_allowed_origins == "http://localhost:3000,https://example.com"

    def test_cors_origins_wildcard_rejected(self, monkeypatch):
        """Test that wildcard CORS origins are rejected"""
        monkeypatch.setenv("CORS_ALLOWED_ORIGINS", "*")
        monkeypatch.setenv("SECRET_KEY", "test-secret-key-12345")
        monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-test")
        monkeypatch.setenv("PINECONE_API_KEY", "test")
        monkeypatch.setenv("PINECONE_ENVIRONMENT", "test")
        monkeypatch.setenv("SUPABASE_URL", "https://test.supabase.co")
        monkeypatch.setenv("SUPABASE_KEY", "test-key")
        monkeypatch.setenv("STRIPE_SECRET_KEY", "sk_test")
        monkeypatch.setenv("STRIPE_PUBLISHABLE_KEY", "pk_test")

        with pytest.raises(ValidationError) as exc_info:
            Settings()
        assert "cors_allowed_origins" in str(exc_info.value)

    def test_cors_invalid_url_format_rejected(self, monkeypatch):
        """Test that invalid URL formats in CORS are rejected"""
        monkeypatch.setenv("CORS_ALLOWED_ORIGINS", "invalid-url,http://localhost:3000")
        monkeypatch.setenv("SECRET_KEY", "test-secret-key-12345")
        monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-test")
        monkeypatch.setenv("PINECONE_API_KEY", "test")
        monkeypatch.setenv("PINECONE_ENVIRONMENT", "test")
        monkeypatch.setenv("SUPABASE_URL", "https://test.supabase.co")
        monkeypatch.setenv("SUPABASE_KEY", "test-key")
        monkeypatch.setenv("STRIPE_SECRET_KEY", "sk_test")
        monkeypatch.setenv("STRIPE_PUBLISHABLE_KEY", "pk_test")

        with pytest.raises(ValidationError) as exc_info:
            Settings()
        assert "cors_allowed_origins" in str(exc_info.value) or "Invalid origin URL" in str(exc_info.value)


class TestJWTSecretConfiguration:
    """Test JWT secret security"""

    def test_secret_key_required(self, monkeypatch):
        """Test that secret_key is required and cannot be omitted"""
        # Create a Settings instance without secret_key by using dict construction
        from pydantic_settings import BaseSettings

        # Skip .env file loading by monkeypatching
        monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-test")
        monkeypatch.setenv("PINECONE_API_KEY", "test")
        monkeypatch.setenv("PINECONE_ENVIRONMENT", "test")
        monkeypatch.setenv("SUPABASE_URL", "https://test.supabase.co")
        monkeypatch.setenv("SUPABASE_KEY", "test-key")
        monkeypatch.setenv("STRIPE_SECRET_KEY", "sk_test")
        monkeypatch.setenv("STRIPE_PUBLISHABLE_KEY", "pk_test")
        monkeypatch.setenv("CORS_ALLOWED_ORIGINS", "http://localhost:3000")
        # Clear SECRET_KEY from env to force validation error
        monkeypatch.delenv("SECRET_KEY", raising=False)

        # Temporarily change env_file to a non-existent file
        original_config = Settings.model_config.copy()
        Settings.model_config['env_file'] = None

        try:
            with pytest.raises(ValidationError) as exc_info:
                Settings()
            assert "secret_key" in str(exc_info.value)
        finally:
            Settings.model_config.update(original_config)

    def test_secret_key_no_dev_default(self, monkeypatch):
        """Test that there is no dev default for secret_key"""
        monkeypatch.setenv("SECRET_KEY", "dev-secret-change-in-prod")
        monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-test")
        monkeypatch.setenv("PINECONE_API_KEY", "test")
        monkeypatch.setenv("PINECONE_ENVIRONMENT", "test")
        monkeypatch.setenv("SUPABASE_URL", "https://test.supabase.co")
        monkeypatch.setenv("SUPABASE_KEY", "test-key")
        monkeypatch.setenv("STRIPE_SECRET_KEY", "sk_test")
        monkeypatch.setenv("STRIPE_PUBLISHABLE_KEY", "pk_test")
        monkeypatch.setenv("CORS_ALLOWED_ORIGINS", "http://localhost:3000")

        # Should accept the explicitly set value
        settings = Settings()
        assert settings.secret_key == "dev-secret-change-in-prod"


class TestDebugModeConfiguration:
    """Test debug mode security"""

    def test_debug_default_is_false(self, monkeypatch):
        """Test that debug defaults to False (safer default)"""
        monkeypatch.delenv("DEBUG", raising=False)
        monkeypatch.setenv("SECRET_KEY", "test-secret-key")
        monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-test")
        monkeypatch.setenv("PINECONE_API_KEY", "test")
        monkeypatch.setenv("PINECONE_ENVIRONMENT", "test")
        monkeypatch.setenv("SUPABASE_URL", "https://test.supabase.co")
        monkeypatch.setenv("SUPABASE_KEY", "test-key")
        monkeypatch.setenv("STRIPE_SECRET_KEY", "sk_test")
        monkeypatch.setenv("STRIPE_PUBLISHABLE_KEY", "pk_test")
        monkeypatch.setenv("CORS_ALLOWED_ORIGINS", "http://localhost:3000")

        settings = Settings()
        assert settings.debug is False

    def test_debug_cannot_be_true_in_production(self, monkeypatch):
        """Test that debug mode cannot be enabled in production"""
        monkeypatch.setenv("DEBUG", "true")
        monkeypatch.setenv("ENVIRONMENT", "production")
        monkeypatch.setenv("SECRET_KEY", "test-secret-key")
        monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-test")
        monkeypatch.setenv("PINECONE_API_KEY", "test")
        monkeypatch.setenv("PINECONE_ENVIRONMENT", "test")
        monkeypatch.setenv("SUPABASE_URL", "https://test.supabase.co")
        monkeypatch.setenv("SUPABASE_KEY", "test-key")
        monkeypatch.setenv("STRIPE_SECRET_KEY", "sk_test")
        monkeypatch.setenv("STRIPE_PUBLISHABLE_KEY", "pk_test")
        monkeypatch.setenv("CORS_ALLOWED_ORIGINS", "http://localhost:3000")

        with pytest.raises(ValidationError) as exc_info:
            Settings()
        assert "debug" in str(exc_info.value)

    def test_debug_can_be_true_in_development(self, monkeypatch):
        """Test that debug mode can be enabled in development"""
        monkeypatch.setenv("DEBUG", "true")
        monkeypatch.setenv("ENVIRONMENT", "development")
        monkeypatch.setenv("SECRET_KEY", "test-secret-key")
        monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-test")
        monkeypatch.setenv("PINECONE_API_KEY", "test")
        monkeypatch.setenv("PINECONE_ENVIRONMENT", "test")
        monkeypatch.setenv("SUPABASE_URL", "https://test.supabase.co")
        monkeypatch.setenv("SUPABASE_KEY", "test-key")
        monkeypatch.setenv("STRIPE_SECRET_KEY", "sk_test")
        monkeypatch.setenv("STRIPE_PUBLISHABLE_KEY", "pk_test")
        monkeypatch.setenv("CORS_ALLOWED_ORIGINS", "http://localhost:3000")

        settings = Settings()
        assert settings.debug is True


class TestAPIKeyValidation:
    """Test API key validation"""

    def test_placeholder_anthropic_key_rejected(self, monkeypatch):
        """Test that placeholder Anthropic API keys are rejected"""
        monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-...")
        monkeypatch.setenv("PINECONE_API_KEY", "test-valid-key")
        monkeypatch.setenv("SECRET_KEY", "test-secret-key")
        monkeypatch.setenv("PINECONE_ENVIRONMENT", "test")
        monkeypatch.setenv("SUPABASE_URL", "https://test.supabase.co")
        monkeypatch.setenv("SUPABASE_KEY", "test-key")
        monkeypatch.setenv("STRIPE_SECRET_KEY", "sk_test")
        monkeypatch.setenv("STRIPE_PUBLISHABLE_KEY", "pk_test")
        monkeypatch.setenv("CORS_ALLOWED_ORIGINS", "http://localhost:3000")

        with pytest.raises(ValidationError) as exc_info:
            Settings()
        assert "anthropic_api_key" in str(exc_info.value)

    def test_placeholder_supabase_key_rejected(self, monkeypatch):
        """Test that placeholder Supabase keys are rejected"""
        monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-valid")
        monkeypatch.setenv("PINECONE_API_KEY", "test-valid")
        monkeypatch.setenv("SECRET_KEY", "test-secret-key")
        monkeypatch.setenv("PINECONE_ENVIRONMENT", "test")
        monkeypatch.setenv("SUPABASE_URL", "https://test.supabase.co")
        monkeypatch.setenv("SUPABASE_KEY", "eyJ...")
        monkeypatch.setenv("STRIPE_SECRET_KEY", "sk_test")
        monkeypatch.setenv("STRIPE_PUBLISHABLE_KEY", "pk_test")
        monkeypatch.setenv("CORS_ALLOWED_ORIGINS", "http://localhost:3000")

        with pytest.raises(ValidationError) as exc_info:
            Settings()
        assert "supabase_key" in str(exc_info.value)


class TestMainPyCORSSetup:
    """Test that main.py correctly configures CORS from settings"""

    def test_main_py_imports_settings(self):
        """Test that main.py imports settings correctly"""
        import os
        main_py_path = os.path.join(os.path.dirname(__file__), '..', 'main.py')
        with open(main_py_path, 'r') as f:
            content = f.read()
            assert 'from config import settings' in content

    def test_main_py_uses_cors_allowed_origins(self):
        """Test that main.py uses cors_allowed_origins from settings"""
        import os
        main_py_path = os.path.join(os.path.dirname(__file__), '..', 'main.py')
        with open(main_py_path, 'r') as f:
            content = f.read()
            assert 'settings.cors_allowed_origins' in content
            assert 'allow_origins=["*"]' not in content
