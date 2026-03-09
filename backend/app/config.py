from pydantic_settings import BaseSettings
from functools import lru_cache
import os


class Settings(BaseSettings):
    # Database (defaults to SQLite for local development; use PostgreSQL in production)
    DATABASE_URL: str = "sqlite:///./sellersense.db"
    REDIS_URL: str = "redis://localhost:6379"

    # LLM Providers (set at least ONE key to enable real AI)
    GROQ_API_KEY: str = ""           # FREE — get key at console.groq.com
    OPENAI_API_KEY: str = ""         # GPT-4o-mini — cheap, high quality
    OPENAI_MODEL: str = "gpt-4o-mini"
    GEMINI_API_KEY: str = ""         # Google Gemini — free tier available

    # AWS (for Bedrock LLM + other AWS services)
    AWS_REGION: str = "ap-south-1"
    AWS_ACCESS_KEY_ID: str = ""
    AWS_SECRET_ACCESS_KEY: str = ""
    S3_BUCKET_NAME: str = "sellersense-data"
    SAGEMAKER_FORECAST_ENDPOINT: str = "sellersense-forecast-endpoint"
    BEDROCK_MODEL_ID: str = "anthropic.claude-3-sonnet-20240229-v1:0"

    # Auth
    JWT_SECRET_KEY: str = "sellersense-jwt-secret-key-change-in-production"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    # App
    FRONTEND_URL: str = "http://localhost:5173"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache()
def get_settings() -> Settings:
    return Settings()
