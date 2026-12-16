from typing import Optional

from sqlalchemy.future import select

from .baseDataModel import BaseDataModel
from .db_scheme import Asset, Project
from .Enum.responseSignal import ResponseSignal

class AssetModel(BaseDataModel):
    def __init__(self, db_client):
        super().__init__(db_client=db_client)
        self.db_client = db_client

    @classmethod
    async def initialize_model(cls, db_client):
        return cls(db_client)

    async def create_asset(self, project_name: str, asset_name: str, asset_type: str,
                           asset_size: float, asset_url: Optional[str] = None):
        async with self.db_client() as session:
            async with session.begin():
                project_id = await session.scalar(
                    select(Project.project_id).where(Project.project_name == project_name)
                )
                if project_id is None:
                    raise ValueError(ResponseSignal.PROJECT_NOT_FOUND.value)

                asset = Asset(
                    asset_project_id=project_id,
                    asset_name=asset_name,
                    asset_type=asset_type,
                    asset_size=asset_size,
                    asset_url=asset_url,
                )
                session.add(asset)
            await session.refresh(asset)
        return asset

    async def get_all_project_assets(self, project_name: str):
        async with self.db_client() as session:
            query = select(Asset).join(
                Project, Asset.asset_project_id == Project.project_id
                ).where(
                    Project.project_name == project_name
                )
            return (await session.scalars(query)).all()

    async def get_asset_by_name(self, asset_name: str):
        async with self.db_client() as session:
            query = select(Asset).where(Asset.asset_name == asset_name)
            return (await session.scalars(query)).all()