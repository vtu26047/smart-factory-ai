import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent

class Settings:
    SECRET_KEY: str = os.getenv("SECRET_KEY", "smart-factory-secret-key-dev-only")
    ALGORITHM: str = os.getenv("ALGORITHM", "HS256")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))
    DATABASE_URL: str = os.getenv("DATABASE_URL", f"sqlite:///{BASE_DIR / 'smart_factory.db'}")
    TRAINED_MODELS_DIR: str = str(BASE_DIR / "trained_models")
    SIMULATION_DATA_DIR: str = str(BASE_DIR / "simulation_data")

settings = Settings()
