from typing import Optional

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DEBUG: bool = True
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    YOUTUBE_COOKIES_PATH: Optional[str] = None

    #Celery Configuration
    CELERY_BROKER_URL: Optional[str] = None
    CELERY_RESULT_BACKEND: Optional[str] = None

    #Redis Configuration
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0
    REDIS_PASSWORD: Optional[str] = None

    #Digital Ocean Spaces Configuration
    SPACES_ACCESS_KEY: str
    SPACES_SECRET_KEY: str
    SPACES_ENDPOINT_URL: str
    SPACES_BUCKET_NAME: str

    class Config:
        case_sensitive = True
        env_file = ".env"

    @property
    def redis_url(self) -> str:
        """Construct Redis URL from components"""
        if self.REDIS_PASSWORD:
            return f"redis://:{self.REDIS_PASSWORD}@{self.REDIS_HOST}:{self.REDIS_PORT}/{self.REDIS_DB}"
        return f"redis://{self.REDIS_HOST}:{self.REDIS_PORT}/{self.REDIS_DB}"

    @property
    def celery_broker_url(self) -> str:
        """Get Celery broker URL, fallback to redis_url"""
        return self.CELERY_BROKER_URL or self.redis_url

    @property
    def celery_result_backend(self) -> str:
        """Get Celery result backend URL, fallback to redis_url"""
        return self.CELERY_RESULT_BACKEND or self.redis_url


settings = Settings()