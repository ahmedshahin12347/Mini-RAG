from fastapi import APIRouter , UploadFile, Depends,status
from fastapi.responses import JSONResponse
from helper import Settings
from controller import DataController
from model.Enum.responseSignal import ResponseSignal


data_controller = DataController()
data_router = APIRouter(
  prefix="/api/v1/data"
)

@data_router.post("/upload/{project_id}")
async def upload_files( file: UploadFile , project_id: str = None, app_settings: Settings = Depends(Settings.get_settings)):
  is_valid, message = data_controller.validate_file(file = file)
  if not is_valid:
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={"message": message}
    )
  else:
    is_uploaded,message = await data_controller.upload_files(project_id=project_id, file=file)
    if is_uploaded :
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={"message": message}
        )
    else:
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"message": message}
        )

