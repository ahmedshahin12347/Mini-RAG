from pydantic import BaseModel,Field,validator
from typing import Optional
from bson import ObjectId
from pymongo import IndexModel,ASCENDING
from datetime import datetime
class Asset(BaseModel):
    id: Optional[ObjectId] = Field(default=None , alias="_id")
    asset_name:str = Field(...,min_length=1)
    asset_url:Optional[str] = Field(default=None ,min_length=1)
    asset_type:str = Field(...,min_length=1)
    asset_size:float = Field(...,gt=0)
    asset_project_id:str = Field(...,min_length=1)
    asset_created_at:datetime = Field(default= datetime.now())    

    class Config:
        arbitrary_types_allowed = True

    @staticmethod
    def get_indexes():
        idx1 = IndexModel([("asset_project_id", ASCENDING),("asset_name", ASCENDING)], name="asset_project_id_name_idx",unique=True)
        return [idx1]
            
        
    

