from pydantic import BaseModel,Field
from typing import Optional
from bson import ObjectId
class Chunk(BaseModel):
    id: Optional[ObjectId] = Field(default=None , alias="_id")
    chunk_project_id:ObjectId
    chunk_no:int = Field(...,gt=0)
    chunk_size:int = Field(...,gt=0)
    chunk_content:str = Field(...,min_length=1)
    chunk_metadata :Optional[dict] = Field(default=None)
    chunk_embedding:Optional[list[float]] = Field(default=None)
   
   
    class Config:
        arbitrary_types_allowed = True