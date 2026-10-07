from fastapi import FastAPI
from routes import base_router,data_router
from motor.motor_asyncio import AsyncIOMotorClient
from helper.configurations import get_settings

app= FastAPI()

@app.on_event("startup")
async def startup_event():
    app_settings = get_settings()
    app.mongo_conn = AsyncIOMotorClient(app_settings.MONGODB_URL)
    app.mongodb_client = app.mongo_conn[app_settings.MONGODB_DATABASE_NAME]
    
@app.on_event("shutdown")
async def shutdown_event():
    app.mongo_conn.close()

app.include_router(base_router)
app.include_router(data_router)


