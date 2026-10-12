from fastapi import APIRouter , UploadFile, Depends, status, Request
from fastapi.responses import JSONResponse
from helper import Settings,get_settings
from controller import DataController,ProcessController
from model.Enum.responseSignal import ResponseSignal
from .schemes import DataScheme
from model import ProjectModel,ChunkModel,Chunk

data_controller = DataController()
data_router = APIRouter(
  prefix="/api/v1/data"
)

@data_router.post("/upload/{project_id}")
async def upload_files( file: UploadFile , request: Request, project_id: str = None, app_settings: Settings = Depends(get_settings)):
  is_valid, message = data_controller.validate_file(file = file)
  if not is_valid:
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={"message": message}
    )
  else:
    is_uploaded,message,file_id= await data_controller.upload_files(project_id=project_id, file=file)
    if is_uploaded :
      project_model= ProjectModel(mongodb_client=request.app.mongodb_client)
      project = await project_model.get_project_or_create_one(project_id)
      return JSONResponse(
          status_code=status.HTTP_200_OK,
          content={
            "message": message,
            "file_id": file_id,
            "project_id": str(project.id)
          }
      )
    else:
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"message": message}
        )

@data_router.post("/process")
async def process_file(body: DataScheme  ,request:Request,app_settings: Settings = Depends(get_settings)):
  process_controller = ProcessController()
  docs , is_valid , message = process_controller.chunk_file(
    file_id=body.file_id,
    chunk_size=body.chunk_size,
    chunk_overlap=body.chunk_overlap
  )
  if not is_valid :
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={"message": message}
    )
  chunk_model = ChunkModel(mongodb_client = request.app.mongodb_client)
  project_model= ProjectModel(mongodb_client=request.app.mongodb_client)
  project = await project_model.get_project_or_create_one(body.project_id)
  
  if body.do_reset == True:
    await chunk_model.delete_chunks_by_project_id(project_id=str(project.id))
  
  chunks_info = await chunk_model.insert_many_chunks(
    chunks=[
      Chunk(
        chunk_project_id=project.id,
        chunk_no=i+1,
        chunk_size=len(chunk.page_content),
        chunk_content=chunk.page_content,
        chunk_metadata=chunk.metadata,
      ) 
      for i,chunk in enumerate(docs)
    ] , batch_size = 30)
  
  return JSONResponse(
      status_code=status.HTTP_200_OK,
      content={
        "message": ResponseSignal.FILE_CHUNCK_SUCCESSFULLY.value,
        "chunks_info": chunks_info
      }
  )