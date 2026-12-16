from contextlib import asynccontextmanager

from fastapi import FastAPI

from helper.configurations import get_settings
from routes import base_router, data_router, nlp_router
from stores.llm import LLMFactory
from stores.vectordb import VectordbFactory
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()

    connection_path = f"postgresql+asyncpg://{settings.POSTGRES_USERNAME}:{settings.POSTGRES_PASSWORD}@{settings.POSTGRES_HOST}:{settings.POSTGRES_PORT}/{settings.POSTGRES_DATABASE_NAME}"
    app.state.db_engine = create_async_engine(connection_path)
    app.state.db_client = async_sessionmaker(
        bind=app.state.db_engine,
        expire_on_commit=False
    )

    app.state.generation_client = LLMFactory.create_generation_provider(config=settings)
    app.state.embedding_client = LLMFactory.create_embedding_provider(config=settings)

    app.state.vectordb_client = VectordbFactory.create(config=settings)
    try:
        yield
    finally:
        await app.state.db_engine.dispose()
        await app.state.vectordb_client.disconnect()


app = FastAPI(lifespan=lifespan)
app.include_router(base_router)
app.include_router(data_router)
app.include_router(nlp_router)
