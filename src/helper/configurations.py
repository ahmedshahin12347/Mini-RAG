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

    POSTGRES_USERNAME : str 
    POSTGRES_PASSWORD : int  
    POSTGRES_DATABASE_NAME : str
    POSTGRES_HOST : str 
    POSTGRES_PORT : int 

    LLM_GENERATION_PROVIDER : str
    LLM_GENERATION_API_KEY : str
    LLM_GENERATION_MODEL : str
    LLM_GENERATION_BASE_URL : str

    LLM_EMBEDDING_PROVIDER : str 
    LLM_EMBEDDING_API_KEY : str 
    LLM_EMBEDDING_MODEL : str 
    LLM_EMBEDDING_MODEL_SIZE : int
    LLM_EMBEDDING_BASE_URL : str
    
    LLM_MAX_INPUT_SIZE : int

    VECTORDB_CONNECTION_PATH : str
    VECTORDB_PROVIDER : str

    LLM_LANGUAGE : str | None = None
    
def get_settings():
    return Settings()