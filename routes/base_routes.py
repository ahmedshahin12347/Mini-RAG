from fastapi import APIRouter
import os

base_router = APIRouter(
  prefix="/api/v1"
)

@base_router.get("/")
async def root_message():
  app_name = os.getenv("APP_NAME")
  app_version = os.getenv("APP_VERSION")
  return {
    "APP_Version": app_version,
    "APP_Name": app_name
  }