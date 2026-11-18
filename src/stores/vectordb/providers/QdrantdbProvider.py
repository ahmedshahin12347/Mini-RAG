from qdrant_client import AsyncQdrantClient,models
import logging
import uuid 
from ..InterfaceVectorDB import InterfaceVectorDB
from model import RetrievedDocument

class QdrantdbProvider(InterfaceVectorDB):
    def __init__(self):
        self.client:AsyncQdrantClient|None = None
        self.logger = logging.getLogger(__name__)
    
    def _to_qdrant_id(self,record_id: str | None) -> str:
        """Qdrant يقبل int أو UUID فقط."""
        try:
            return str(uuid.UUID(str(record_id)))
        except ValueError:
            return str(uuid.uuid5(uuid.NAMESPACE_DNS, str(record_id)))

    # ---------------- CONNECTION FUNCTIONS ---------------
    def connect(self,conn_path:str):
        self.client = AsyncQdrantClient(path=conn_path)  

    async def disconnect(self):
        if self.client is not None:
            await self.client.close()
            self.client = None

    def try_connection(self)->bool:
        return self.client is not None

    def _ensure_connected(self) -> None:
        if not self.try_connection():
            raise RuntimeError("Not connected. Call connect() first.")
        
    # ---------------- COLLECTION FUNCTIONS ---------------
    async def is_exist_collection(self,collection_name:str) -> bool:
        self._ensure_connected()
        return await self.client.collection_exists(collection_name=collection_name)
        

    async def get_collection_info(self,collection_name: str) :
        if not await self.is_exist_collection(collection_name=collection_name):
            return None
        obj_collection_info = await self.client.get_collection(collection_name=collection_name)
        dict_collection_info = obj_collection_info.model_dump()
        return dict_collection_info

    async def delete_collection(self,collection_name:str) -> bool :
        if await self.is_exist_collection(collection_name=collection_name):
            await self.client.delete_collection(collection_name=collection_name)
            return True
        self.logger.error("Collection Name Isn't Exist !!")
        return False

    async def get_all_collections(self) -> list :
        self._ensure_connected()
        response = await self.client.get_collections()
        names = [c.name for c in response.collections]
        return names

    async def create_collection(self,collection_name:str,vector_size:int,distance_method:str='cosine') -> bool :
        if not await self.is_exist_collection(collection_name=collection_name): 
            await self.client.create_collection(
                collection_name=collection_name,
                vectors_config=models.VectorParams(size=vector_size, distance=models.Distance[distance_method.upper()])
                )
            return True
        self.logger.error("Error in creating collection : There is another Collection with the Same Name")
        return False

    # ---------------- RECORDS FUNCTIONS ---------------
    async def insert_one_record(self,collection_name:str,text:str,vector:list[float],record_id:str,metadata:dict|None=None):
        if not await self.is_exist_collection(collection_name):
            self.logger.error("Can't insert: collection '%s' doesn't exist.", collection_name)
            return False
        try:
            await self.client.upsert(
                collection_name=collection_name,
                points=[
                    models.PointStruct(
                        id=self._to_qdrant_id(record_id),
                        vector=vector,
                        payload={"text": text, "metadata": metadata or {}},
                    )
                ],
            )
        except Exception as e:
            self.logger.error("Error while inserting record: %s", e)
            return False
        return True


    async def insert_many_records(self,collection_name:str,texts:list[str],
                            vectors:list[list[float]],record_ids:list[str],
                            metadatas: list[dict] | None = None,batch_size: int = 64) -> bool:
        if not await self.is_exist_collection(collection_name):
            self.logger.error("Can't insert: collection '%s' doesn't exist.", collection_name)
            return False

        if record_ids is None or len(record_ids) == 0:
            self.logger.error("Can't insert: error in record_ids.")
            return False
        
        len_texts = len(texts)
        metadatas = metadatas if metadatas is not None else [{} for _ in range(len_texts)]

        if not (len_texts == len(vectors) == len(metadatas) == len(record_ids)):
            self.logger.error("texts, vectors, metadata and ids must have the same length.")
            return False

        try:
            for i in range(0, len_texts, batch_size):
                end = i + batch_size
                points = [
                    models.PointStruct(
                        id=self._to_qdrant_id(rid),
                        vector=vec,
                        payload={"text": txt, "metadata": meta or {}},
                    )
                    for txt, vec, meta, rid in zip(
                        texts[i:end], vectors[i:end],
                        metadatas[i:end], record_ids[i:end],
                    )
                ]
                await self.client.upsert(collection_name=collection_name, points=points)
        except Exception as e:
            self.logger.error("Error while inserting batch: %s", e)
            return False
        return True

    async def search_by_vector(self, collection_name: str,
            query_vector: list[float], limit: int = 5) -> list[RetrievedDocument]:

        if not await self.is_exist_collection(collection_name):
            self.logger.error("Can't search: collection '%s' doesn't exist.", collection_name)
            return []
            
        self._ensure_connected()
        response = await self.client.query_points(
            collection_name=collection_name,
            query=query_vector,
            limit=limit)

        retrieved_docs = [RetrievedDocument(
                text = point.payload['text'],
                score = point.score)
                for point in response.points]
        return retrieved_docs