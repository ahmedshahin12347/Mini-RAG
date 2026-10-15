from fastapi import APIRouter , UploadFile, Depends, status, Request
from fastapi.responses import JSONResponse
import os
from helper import Settings,get_settings
from controller import DataController,ProcessController
from model.Enum import ResponseSignal,AssetType
from .schemes import DataScheme
from model import ProjectModel,ChunkModel,Chunk,AssetModel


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
      project_model= await ProjectModel.initialize_model(mongodb_client=request.app.mongodb_client)
      project = await project_model.get_project_or_create_one(project_id)
      asset_model = await AssetModel.initialize_model(mongodb_client=request.app.mongodb_client)
      file_path = data_controller.get_file_path(project_id=project_id,file_name=file_id) #get file path
      file_size = round((os.path.getsize(file_path))/(1024*1024),6) #get file size in MB
      asset = await asset_model.get_asset_or_create_one(asset_name=file_id,
                                                        project_id=project_id,
                                                        asset_size=file_size,
                                                        asset_url=file_path,
                                                        asset_type=AssetType.FILE.value
                                                        )
      return JSONResponse(
          status_code=status.HTTP_200_OK,
          content={
            "message": message,
            "file_id": file_id,
            "asset_id": str(asset.id),
            "asset_type":asset.asset_type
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
  chunk_model = await ChunkModel.initialize_model(mongodb_client = request.app.mongodb_client)
  project_model= await ProjectModel.initialize_model(mongodb_client=request.app.mongodb_client)
  project = await project_model.get_project_or_create_one(body.project_id)
  
  if body.do_reset == True:
    await chunk_model.delete_chunks_by_project_id(project_id=str(project.id))
  
  chunks_info = await chunk_model.insert_many_chunks(
    chunks=[
      Chunk(
        chunk_project_id=project.id,
        chunk_file_id=body.file_id,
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