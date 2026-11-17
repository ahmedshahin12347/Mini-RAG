from .baseDataModel import BaseDataModel
from .db_scheme import Chunk
from .Enum import DataBaseStructure
from bson.objectid import ObjectId

class ChunkModel(BaseDataModel):
    def __init__(self, mongodb_client):
        super().__init__(mongodb_client = mongodb_client)
    
    @classmethod
    async def initialize_model(cls,mongodb_client):
        chunk_model = cls(mongodb_client)
        await chunk_model.check_or_create_collection(
            collection_name=DataBaseStructure.MONGODB_COLLECTION_CHUNKS.value,
            indexes=Chunk.get_indexes())
        return chunk_model
    
    async def create_chunk(self, chunk : Chunk ):
        record = await self.collection.insert_one(chunk.dict(exclude_none=True,exclude_unset=True,by_alias=True))
        chunk.id = record.inserted_id
        return chunk
    async def get_chunk(self, chunk_id : str):
        record = await self.collection.find_one({"_id":ObjectId(chunk_id)})
        if record is None:
            return None
        return Chunk(**record)

    async def calc_total_pages(self,filters : dict,page_size: int = 10):
        doc_count = await self.collection.count_documents(filters)
        total_pages = doc_count // page_size
        if doc_count % page_size > 0:
            total_pages += 1
        return total_pages

    async def get_chunks_by(self,filters : dict,page_size: int = 10,page_no: int = 1,sort_by="_id",order=1):
        cursor = self.collection.find(filters).sort(sort_by,order).skip((page_no - 1) * page_size).limit(page_size)
        chunks=[]
        async for chunk in cursor:
            chunks.append(Chunk(**chunk))
        return chunks 

    async def get_chunks_by_project_id(self,project_id : str,page_size: int = 10,page_no: int = 1):
        doc_count = await self.collection.count_documents({"chunk_project_id":ObjectId(project_id)})
        total_pages = doc_count // page_size
        if doc_count % page_size > 0:
            total_pages += 1
        cursor = self.collection.find({"chunk_project_id":ObjectId(project_id)}).sort("_id").skip((page_no - 1) * page_size).limit(page_size)
        chunks=[]
        async for chunk in cursor:
            chunks.append(Chunk(**chunk))
        return chunks , total_pages  
    
    async def get_chunk_by_file_id_and_chunk_no(self,file_id : str, chunk_no : int):
        record = await self.collection.find_one({"chunk_file_id":file_id,"chunk_no":chunk_no})
        if record is None:
            return None
        return Chunk(**record)
        
    async def insert_many_chunks(self,chunks : list[Chunk], batch_size : int = 100):
        inserted_count = 0
        for i in range(0,len(chunks),batch_size):
            batch = chunks[i:i+batch_size]
            inserted_chunks = await self.collection.insert_many([chunk.dict(exclude_none=True,exclude_unset=True,by_alias=True) for chunk in batch])
            inserted_count += len(inserted_chunks.inserted_ids)
        return inserted_count

    async def delete_chunks_by_project_id(self,project_id : str):
        result = await self.collection.delete_many({"chunk_project_id":ObjectId(project_id)})
        return result.deleted_count
    