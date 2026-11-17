from contextlib import asynccontextmanager

from fastapi import FastAPI
from motor.motor_asyncio import AsyncIOMotorClient

from helper.configurations import get_settings
from routes import base_router, data_router, nlp_router
from stores.llm import LLMFactory
from stores.vectordb import VectordbFactory


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()

    app.state.mongo_conn = AsyncIOMotorClient(settings.MONGODB_URL)
    app.state.mongodb_client = app.state.mongo_conn[settings.MONGODB_DATABASE_NAME]

    app.state.generation_client = LLMFactory.create_generation_provider(config=settings)
    app.state.embedding_client = LLMFactory.create_embedding_provider(config=settings)

    app.state.vectordb_client = VectordbFactory.create(config=settings)
    try:
        yield
    finally:
        app.state.mongo_conn.close()
        await app.state.vectordb_client.disconnect()


app = FastAPI(lifespan=lifespan)
app.include_router(base_router)
app.include_router(data_router)
app.include_router(nlp_router)
