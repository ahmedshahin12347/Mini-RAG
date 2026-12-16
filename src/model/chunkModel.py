from .baseDataModel import BaseDataModel
from .db_scheme import Chunk, Asset, Project
from sqlalchemy.future import select
from sqlalchemy import func, delete

class ChunkModel(BaseDataModel):
    def __init__(self, db_client):
        super().__init__(db_client=db_client)
        self.db_client = db_client

    @classmethod
    async def initialize_model(cls, db_client):
        return cls(db_client)

    async def create_chunk(self, chunk: Chunk):
        async with self.db_client() as session:
            async with session.begin():
                session.add(chunk)
            await session.refresh(chunk)
        return chunk

    async def get_chunk(self, chunk_id: int):
        async with self.db_client() as session:
            query = select(Chunk).where(Chunk.chunk_id == chunk_id)
            result = await session.execute(query)
            return result.scalar_one_or_none()

    async def calc_total_pages(self, filters: dict, page_size: int = 10):
        async with self.db_client() as session:
            query = select(func.count()).select_from(Chunk).filter_by(**filters)
            total = await session.scalar(query)
        return (total + page_size - 1) // page_size

    async def get_chunks_by(self, filters: dict, page_size: int = 10,
                            page_no: int = 1, sort_by: str = "chunk_id", order: int = 1):
        column = getattr(Chunk, sort_by)
        async with self.db_client() as session:
            query = (
                select(Chunk)
                .filter_by(**filters)
                .order_by(column.asc() if order == 1 else column.desc())
                .offset((page_no - 1) * page_size)
                .limit(page_size)
            )
            return (await session.scalars(query)).all()

    async def get_chunks_by_project_name(self, project_name: str,
                                         page_size: int = 10, page_no: int = 1):
        async with self.db_client() as session:
            project_id = await session.scalar(
                select(Project.project_id).where(Project.project_name == project_name)
            )

        if project_id is None:
            return [], 0

        filters = {"chunk_project_id": project_id}
        total_pages = await self.calc_total_pages(filters, page_size)
        chunks = await self.get_chunks_by(filters, page_size, page_no)
        return chunks, total_pages

    async def get_chunk_by_asset_name_and_chunk_no(self, asset_name: str, chunk_no: int):
        async with self.db_client() as session:
            query = (
                select(Chunk)
                .join(Asset, Chunk.chunk_asset_id == Asset.asset_id)
                .where(Asset.asset_name == asset_name, Chunk.chunk_no == chunk_no)
            )
            result = await session.execute(query)
            return result.scalar_one_or_none()

    async def insert_many_chunks(self, chunks: list[Chunk], batch_size: int = 100):
        async with self.db_client() as session:
            for i in range(0, len(chunks), batch_size):
                async with session.begin():
                    session.add_all(chunks[i:i + batch_size])
        return len(chunks)

    async def delete_chunks_by_project_name(self, project_name: str):
        async with self.db_client() as session:
            async with session.begin():
                project_id = await session.scalar(
                    select(Project.project_id).where(Project.project_name == project_name)
                )
                if project_id is None:
                    return 0
                result = await session.execute(
                    delete(Chunk).where(Chunk.chunk_project_id == project_id)
                )
        return result.rowcount