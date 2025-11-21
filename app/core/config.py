"""
Global Configuration
"""
import os
from pathlib import Path
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings"""
    
    # Project paths
    BASE_DIR: Path = Path(__file__).parent.parent.parent
    MODELS_DIR: Path = BASE_DIR / "models"
    DATA_DIR: Path = BASE_DIR / "data"
    REGISTERED_FACES_DIR: Path = DATA_DIR / "registered_faces"
    LOGS_DIR: Path = DATA_DIR / "logs"
    
    # Database
    DATABASE_URL: str = f"sqlite:///{DATA_DIR}/db.sqlite3"
    
    # Model paths
    YOLO_MODEL_PATH: Path = MODELS_DIR / "yolov8n-face.pt"
    INSIGHTFACE_MODEL_DIR: Path = MODELS_DIR / "insightface"
    
    # Recognition settings
    RECOGNITION_THRESHOLD: float = 0.6
    DETECTION_CONFIDENCE: float = 0.5
    
    # Face processing
    FACE_SIZE: tuple = (112, 112)
    
    # API settings
    API_TITLE: str = "Face Recognition API"
    API_VERSION: str = "1.0.0"
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    
    class Config:
        env_file = ".env"
        case_sensitive = True


# Create settings instance
settings = Settings()

# Ensure directories exist
settings.MODELS_DIR.mkdir(parents=True, exist_ok=True)
settings.DATA_DIR.mkdir(parents=True, exist_ok=True)
settings.REGISTERED_FACES_DIR.mkdir(parents=True, exist_ok=True)
settings.LOGS_DIR.mkdir(parents=True, exist_ok=True)
