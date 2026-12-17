import os

from fastapi import APIRouter, Depends, Request, UploadFile, status
from fastapi.responses import JSONResponse

from controller import DataController, ProcessController
from helper import Settings, get_settings
from model import AssetModel, Chunk, ChunkModel, ProjectModel
from model.Enum import AssetType, ResponseSignal

from .schemes import DataScheme

data_controller = DataController()
data_router = APIRouter(
  prefix="/api/v1/data",tags= ["Data"]
)

@data_router.post("/upload/{project_name}")
async def upload_files(file: UploadFile, request: Request, project_name: str,
                       settings: Settings = Depends(get_settings)):
    is_valid, message = data_controller.validate_file(file=file)
    if not is_valid:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"message": message},
        )

    is_uploaded, message, asset_id = await data_controller.upload_files(
        project_name=project_name, file=file)
    if not is_uploaded:
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"message": message},
        )

    db_client = request.app.state.db_client
    project_model = await ProjectModel.initialize_model(db_client=db_client)
    await project_model.get_project_or_create_one(project_name)  # لازم قبل create_asset

    file_path = data_controller.get_file_path(project_name=project_name, file_name=asset_id)
    file_size = round(os.path.getsize(file_path) / (1024 * 1024), 6)  # MB

    asset_model = await AssetModel.initialize_model(db_client=db_client)
    asset = await asset_model.create_asset(
        project_name=project_name,
        asset_name=asset_id,
        asset_type=AssetType.FILE.value,
        asset_size=file_size,
        asset_url=file_path,
    )

    return JSONResponse(
        status_code=status.HTTP_200_OK,
        content={
            "message": message,
            "asset_name": asset_id,
            "asset_id": str(asset.asset_id),  # str عشان UUID مش بيتحول لـ JSON
            "asset_type": asset.asset_type,
        },
    )
    
@data_router.post("/process")
async def process_file(body: DataScheme, request: Request,
                       settings: Settings = Depends(get_settings)):
    db_client = request.app.state.db_client
    process_controller = ProcessController()
    project_model = await ProjectModel.initialize_model(db_client=db_client)
    asset_model = await AssetModel.initialize_model(db_client=db_client)
    chunk_model = await ChunkModel.initialize_model(db_client=db_client)

    try:
        project = await project_model.get_project_by_name(body.project_name)
    except ValueError:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={"message": ResponseSignal.PROJECT_NOT_FOUND.value})

    if body.asset_name is None:
        assets = await asset_model.get_all_project_assets(project_name=body.project_name)
    else:
        assets = await asset_model.get_asset_by_name(asset_name=body.asset_name)
        assets = [a for a in assets if a.asset_project_id == project.project_id]

    if not assets:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={"message": ResponseSignal.ASSET_NOT_FOUND.value})

    if body.do_reset:
        await chunk_model.delete_chunks_by_project_name(project_name=body.project_name)

    n_assets_processed = 0
    n_assets_skipped = 0
    n_chunks_created = 0

    for asset in assets:
        if await chunk_model.get_chunk_by_asset_name_and_chunk_no(
                asset_name=asset.asset_name, chunk_no=1):
            n_assets_skipped += 1
            continue

        docs, is_valid, message = process_controller.chunk_file(
            asset_name=asset.asset_name,
            chunk_size=body.chunk_size,
            chunk_overlap=body.chunk_overlap,
        )
        if not is_valid:
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={"message": message})

        n_chunks_created += await chunk_model.insert_many_chunks(
            chunks=[
                Chunk(
                    chunk_project_id=project.project_id,
                    chunk_asset_id=asset.asset_id,
                    chunk_no=i + 1,
                    chunk_size=len(doc.page_content),
                    chunk_content=doc.page_content,
                    chunk_metadata=doc.metadata,
                )
                for i, doc in enumerate(docs)
            ],
            batch_size=30,
        )
        n_assets_processed += 1

    return JSONResponse(
        status_code=status.HTTP_200_OK,
        content={
            "message": ResponseSignal.FILE_CHUNCK_SUCCESSFULLY.value,
            "n_assets_processed": n_assets_processed,
            "n_assets_skipped": n_assets_skipped,
            "n_chunks_created": n_chunks_created,
        },
    )