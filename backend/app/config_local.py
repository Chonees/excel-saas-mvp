from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    # Database - Using SQLite for local development
    DATABASE_URL: str = "sqlite:///./excel_saas.db"
    
    # Redis - Will mock in development
    REDIS_URL: str = "redis://localhost:6379"
    
    # MinIO - Use local filesystem instead
    MINIO_ENDPOINT: str = "localhost:9000"
    MINIO_ACCESS_KEY: str = "minioadmin"
    MINIO_SECRET_KEY: str = "minioadmin123"
    MINIO_SECURE: bool = False
    MINIO_BUCKET: str = "excel-files"
    USE_LOCAL_STORAGE: bool = True  # Use filesystem instead of MinIO
    LOCAL_STORAGE_PATH: str = "./storage"
    
    # JWT
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # CORS
    BACKEND_CORS_ORIGINS: list = ["http://localhost:3000", "http://localhost:5173"]
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()
