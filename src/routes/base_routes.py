from fastapi import APIRouter,Depends
import os
from helper import get_settings , Settings

base_router = APIRouter(
  prefix="/api/v1"
)

@base_router.get("/")
async def root_message(app_settings : Settings = Depends(get_settings)):
  return {
    "APP_Version": app_settings.APP_VERSION,
    "APP_Name": app_settings.APP_NAME
  }