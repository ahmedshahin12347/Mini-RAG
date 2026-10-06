from fastapi import APIRouter , UploadFile, Depends,status
from fastapi.responses import JSONResponse
from helper import Settings
from controller import DataController,ProcessController
from model.Enum.responseSignal import ResponseSignal
from .schemes import DataScheme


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
    is_uploaded,message,file_id= await data_controller.upload_files(project_id=project_id, file=file)
    if is_uploaded :
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={
              "message": message,
              "file_id": file_id
            }
        )
    else:
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"message": message}
        )

@data_router.post("/process")
async def process_file(body: DataScheme ,app_settings: Settings = Depends(Settings.get_settings)):
  process_controller = ProcessController()
  file_content = process_controller.get_chunk_file_content(file_id=body.file_id,chunk_size=body.chunk_size,chunk_overlap=body.chunk_overlap)
  file_metadata = process_controller.get_chunk_file_metadata(file_id=body.file_id,chunk_size=body.chunk_size,chunk_overlap=body.chunk_overlap)
  if file_content  == ResponseSignal.FILE_EMPTY.value :
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={"message": ResponseSignal.FILE_EMPTY.value}
    )
  return file_content ,file_metadata