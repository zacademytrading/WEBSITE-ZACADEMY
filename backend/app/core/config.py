from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    # API Info
    APP_NAME: str = "ZAcademy AI Trading Engine"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    
    # Server
    SERVER_HOST: str = "0.0.0.0"
    SERVER_PORT: int = 8000
    
    # Database
    DATABASE_URL: str = "sqlite:///./zacademy.db"
    # For PythonAnywhere: DATABASE_URL = "postgresql://user:password@host/dbname"
    
    # API Keys (Twelve Data)
    TWELVE_DATA_KEYS: list = [
        "1f570a07a8cb48a38396f0da7cff8831",
        "03cd5f8a162f40ccba1efa04bc84159c",
        "0744dad213344de9a26c41c23a115c97",
    ]
    
    # Trading Config
    SYMBOL: str = "XAU/USD"
    
    # JWT
    SECRET_KEY: str = "zacademy-ai-trading-engine-secret-key-2024"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Redis (optional, for caching)
    REDIS_URL: Optional[str] = None
    
    # Timezone
    TIMEZONE: str = "UTC"
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()
