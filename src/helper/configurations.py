from pydantic_settings import BaseSettings,SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
    )
    APP_NAME :str
    APP_VERSION :str

    FILE_MAX_SIZE_MB : int
    FILE_ALLOWED_TYPES : list
    FILE_UPLOAD_DIR : str
    FILE_CHUNK_SIZE_MB : int

    MONGODB_URL : str
    MONGODB_DATABASE_NAME : str

    GENERATION_MODEL : str
    EMBEDDING_MODEL : str
    MAX_INPUT_SIZE : int

    LLM_PROVIDER : str
    LLM_API_KEY : str
    BASE_URL : str

    VECTORDB_CONNECTION_PATH : str
    VECTORDB_PROVIDER : str

def get_settings():
    return Settings()