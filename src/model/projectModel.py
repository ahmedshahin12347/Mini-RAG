from .baseDataModel import BaseDataModel
from .db_scheme import Project
from sqlalchemy.future import select
from sqlalchemy import func

class ProjectModel(BaseDataModel):
    def __init__(self, db_client):
        super().__init__(db_client=db_client)
        self.db_client = db_client

    @classmethod
    async def initialize_model(cls, db_client):
        return cls(db_client)

    async def create_project(self, project: Project):
        async with self.db_client() as session:
            async with session.begin():
                session.add(project)
            await session.refresh(project)
        return project

    async def get_project_or_create_one(self, project_name: str):
        async with self.db_client() as session:
            query = select(Project).where(Project.project_name == project_name)
            result = await session.execute(query)
            project = result.scalar_one_or_none()

        if project is None:
            project = await self.create_project(Project(project_name=project_name))
        return project

    async def get_all_projects(self, page_size: int = 10, page_no: int = 1):
        async with self.db_client() as session:
            total_projects = await session.scalar(select(func.count(Project.project_id)))
            total_pages = (total_projects + page_size - 1) // page_size

            query = select(Project).offset((page_no - 1) * page_size).limit(page_size)
            projects = (await session.scalars(query)).all()
            return projects, total_pages

    async def get_project_by_name(self, project_name: str):
        async with self.db_client() as session:
            query = select(Project).where(Project.project_name == project_name)
            result = await session.execute(query)
            project = result.scalar_one_or_none()

        if project is None:
            raise ValueError(f"Project with name {project_name} not found")
        return project