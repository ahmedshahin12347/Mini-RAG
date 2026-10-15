from pydantic import BaseModel,Field
from typing import Optional
from bson import ObjectId
from pymongo import IndexModel,ASCENDING
class Chunk(BaseModel):
    id: Optional[ObjectId] = Field(default=None , alias="_id")
    chunk_project_id:ObjectId
    chunk_file_id:Optional[str] = Field(default=None)
    chunk_no:int = Field(...,gt=0)
    chunk_size:int = Field(...,gt=0)
    chunk_content:str = Field(...,min_length=1)
    chunk_metadata :Optional[dict] = Field(default=None)
    chunk_embedding:Optional[list[float]] = Field(default=None)
   
   
    class Config:
        arbitrary_types_allowed = True
   
    @staticmethod
    def get_indexes():
        idx1 = IndexModel([('chunk_project_id', ASCENDING)], name="chunk_project_id_idx",unique=False)
        idx2 = IndexModel([('chunk_file_id', ASCENDING),('chunk_no', ASCENDING)], name="chunk_file_id_project_id_idx",unique=True)
        return  [idx1,idx2]
    