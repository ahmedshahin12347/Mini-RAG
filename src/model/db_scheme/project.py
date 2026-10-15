from pydantic import BaseModel,Field,validator
from typing import Optional
from bson import ObjectId
from pymongo import IndexModel,ASCENDING
class Project(BaseModel):
    id: Optional[ObjectId] = Field(default=None , alias="_id")
    project_id:str = Field(...,min_length=1)
    

    @validator("project_id")
    def project_id_validation(cls, value):
        if value.isalnum():
            return value
        raise ValueError("project_id must be alphanumeric")


    class Config:
        arbitrary_types_allowed = True

    @staticmethod
    def get_indexes():
        idx1 = IndexModel([('project_id', ASCENDING)], name="project_id_idx",unique=True)
        return [idx1]
            
        
    

