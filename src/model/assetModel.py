from .baseDataModel import BaseDataModel
from .db_scheme import Asset
from bson.objectid import ObjectId
from model import DataBaseStructure
from typing import Optional
import os
from datetime import datetime
from .Enum.responseSignal import ResponseSignal
class AssetModel(BaseDataModel):
    def __init__(self,mongodb_client):
        super().__init__(mongodb_client=mongodb_client)
    
    @classmethod
    async def initialize_model(cls,mongodb_client):
        asset_model = cls(mongodb_client)
        await asset_model.check_or_create_collection(
            collection_name=DataBaseStructure.MONGODB_COLLECTION_ASSETS.value,
            indexes=Asset.get_indexes())
        return asset_model

    async def create_asset(self,project_id:str,asset_name:str, asset_type:str,asset_size:float,asset_url:Optional[str]=None):
        asset = Asset(
            asset_project_id=project_id,
            asset_name=asset_name,
            asset_url=asset_url,
            asset_size=asset_size,
            asset_type=asset_type,
            asset_created_at=datetime.now()
        )
        result = await self.collection.insert_one(asset.dict(exclude_none=True,exclude_unset=True))
        asset.id = str(result.inserted_id)
        return asset
  
    async def get_all_project_assets(self,asset_project_id:str):
        if asset_project_id is None or asset_project_id == "":
            raise ValueError(ResponseSignal.PROJECT_NOT_FOUND.value)
        docs = await self.collection.find({"asset_project_id": asset_project_id}).to_list(length=None)
        assets = [Asset(**doc) for doc in docs]
        return assets
    async def get_asset_by_name(self,asset_name:str):
        doc = await self.collection.find_one({"asset_name": asset_name})
        if doc is None:
            raise ValueError(ResponseSignal.ASSET_NAME_NOT_FOUND.value)
        asset = [Asset(**doc)]
        return asset
        
        