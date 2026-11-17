from fastapi import APIRouter,Depends
import os
from helper import get_settings , Settings

base_router = APIRouter(
  prefix="/api/v1", tags=["Base"]
)

@base_router.get("/")
async def root_message(settings : Settings = Depends(get_settings)):
  return {
    "APP_Version": settings.APP_VERSION,
    "APP_Name": settings.APP_NAME
  }