import os
from pydantic_settings import BaseSettings
from pathlib import Path


class Settings(BaseSettings):
    app_name: str = "Smart Parking Detection API"
    database_url: str = "sqlite:///./parking.db"
    upload_dir: str = "uploads"
    
    class Config:
        env_file = ".env"


settings = Settings()

UPLOAD_DIR = Path(__file__).parent.parent / settings.upload_dir
UPLOAD_DIR.mkdir(exist_ok=True)