from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    ENVIRONMENT: str = "local"
    LOG_LEVEL: str = "INFO"

    DATABASE_URL: str = "postgresql+asyncpg://pipelinemedic:pipelinemedic_secret@localhost:5432/pipelinemedic_db"

    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "mistral"

    OPENMETADATA_URL: str = "http://localhost:8585/api"
    OPENMETADATA_TOKEN: str = ""

    class Config:
        env_file = ".env"


settings = Settings()
