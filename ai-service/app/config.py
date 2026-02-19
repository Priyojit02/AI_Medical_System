from pydantic_settings import BaseSettings
from functools import lru_cache
from typing import Optional


class Settings(BaseSettings):
    app_name: str = "Healthcare AI Service"
    app_version: str = "1.0.0"
    debug: bool = False
    
    # Server
    host: str = "0.0.0.0"
    port: int = 8000
    
    # Redis
    redis_host: str = "localhost"
    redis_port: int = 6379
    redis_password: Optional[str] = None
    
    # Model paths
    disease_model_path: str = "app/ml_models/trained/disease_model.pkl"
    symptom_model_path: str = "app/ml_models/trained/symptom_model.h5"
    xray_model_path: str = "app/ml_models/trained/xray_model.h5"
    
    # API Keys
    openai_api_key: Optional[str] = None
    
    # Logging
    log_level: str = "INFO"
    
    class Config:
        env_file = ".env"


@lru_cache()
def get_settings():
    return Settings()


settings = get_settings()
