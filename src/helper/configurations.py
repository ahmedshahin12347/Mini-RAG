from pydantic_settings import BaseSettings,SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
    )
    APP_NAME :str
    APP_VERSION :str
    OPENAI_API_KEY: str

    FILE_MAX_SIZE_MB : int
    FILE_ALLOWED_TYPES : list
    FILE_UPLOAD_DIR : str
    FILE_CHUNK_SIZE_MB : int

    MONGODB_URL : str
    MONGODB_DATABASE_NAME : str

def get_settings():
    return Settings()