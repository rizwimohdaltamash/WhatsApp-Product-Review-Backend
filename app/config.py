"""Configuration settings for the application."""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Database connection string
    DATABASE_URL: str
    
    # Twilio API credentials
    TWILIO_ACCOUNT_SID: str
    TWILIO_AUTH_TOKEN: str
    
    # Backend host URL for webhooks
    HOST_URL: str
    
    # Redis connection URL (optional, for Redis session storage)
    REDIS_URL: str = "redis://localhost:6379/0"
    
    class Config:
        env_file = ".env"


# Global settings instance
settings = Settings()
