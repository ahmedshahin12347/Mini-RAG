from .baseDataModel import BaseDataModel
from .db_scheme import Project
from bson.objectid import ObjectId
from helper import get_settings
from model import DataBaseStructure
class ProjectModel(BaseDataModel):
    def __init__(self,mongodb_client):
        super().__init__(mongodb_client=mongodb_client)
    
    @classmethod
    async def initialize_model(cls,mongodb_client):
        project_model = cls(mongodb_client)
        await project_model.check_or_create_collection(
            collection_name=DataBaseStructure.MONGODB_COLLECTION_PROJECT.value,
            indexes=Project.get_indexes())
        return project_model

    async def get_project_or_create_one(self,project_id:str):
        record = await self.collection.find_one({"project_id": project_id})
        if record is None:
            project = Project(project_id=project_id)
            result = await self.collection.insert_one(project.dict(exclude_none=True,exclude_unset=True))
            project.id = result.inserted_id
            return project
        return Project(**record)

    async def get_all_projects(self,page_size: int = 10,page_no: int = 1):
        doc_count = await self.collection.count_documents({})
        total_pages = doc_count // page_size
        if doc_count % page_size > 0:
            total_pages += 1
        try:
            cursor = self.collection.find({}).skip((page_no - 1) * page_size).limit(page_size)
        except ValueError as e:
            raise ValueError(f"Error while fetching projects: {e}")
        projects = []
        async for project in cursor:
            projects.append(Project(**project))
        return projects , total_pages

    async def get_project_by_id(self,project_id:str):
        record = await self.collection.find_one({"project_id": project_id})
        if record is None:
            return None
        return Project(**record)
    
        