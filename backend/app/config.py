from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Last Broadcast API"
    database_url: str = "postgresql+psycopg://postgres:postgres@localhost:5432/last_broadcast"
    media_root: str = "./media"
    frontend_origin: str = "http://localhost:3000"
    embedding_model: str = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
    hf_token: str = ""
    hf_model: str = "Qwen/Qwen2.5-7B-Instruct-1M"
    hf_base_url: str = "https://router.huggingface.co/v1"
    elevenlabs_api_key: str = ""
    model_config = SettingsConfigDict(env_file="../.env", extra="ignore")


settings = Settings()


def sqlalchemy_database_url() -> str:
    """Normalize Render's postgres:// URL for SQLAlchemy's psycopg driver."""
    url = settings.database_url
    if url.startswith("postgres://"):
        return url.replace("postgres://", "postgresql+psycopg://", 1)
    if url.startswith("postgresql://"):
        return url.replace("postgresql://", "postgresql+psycopg://", 1)
    return url
