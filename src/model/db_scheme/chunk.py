from pydantic import BaseModel,Field
from typing import Optional
from bson import ObjectId
class Chunk(BaseModel):
    _id: Optional[ObjectId]
    project_id:ObjectId
    chunk_id:str = Field(...,min_length=1)
    chunk_no:int = Field(...,gt=0)
    chunk_size:int = Field(...,gt=0)
    chunk_content:str = Field(...,min_length=1)
    chunk_metadata :Optional[dict] = Field(..., None,json_schema_extra={"description": "Metadata of the chunk"})
   
   
    class Config:
        arbitrary_types_allowed = True