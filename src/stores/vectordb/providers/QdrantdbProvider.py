from ..InterfaceVectorDB import InterfaceVectorDB
from qdrant_client import QdrantClient,models
import logging
import uuid 

class QdrantdbProvider(InterfaceVectorDB):
    def __init__(self):
        self.client = None
        self.logger = logging.getLogger(__name__)
    
    @staticmethod
    def _to_qdrant_id(record_id: str | None) -> str:
        """Qdrant يقبل int أو UUID فقط."""
        if record_id is None:
            return str(uuid.uuid4())
        try:
            return str(uuid.UUID(str(record_id)))
        except ValueError:
            return str(uuid.uuid5(uuid.NAMESPACE_DNS, str(record_id)))

    # ---------------- CONNECTION FUNCTIONS ---------------
    def connect(self,conn_path:str):
        self.client = QdrantClient(path=conn_path)  

    def disconnect(self):
        if self.client is not None:
            self.client.close()
            self.client = None

    def try_connection(self)->bool:
        return self.client is not None

    def _ensure_connected(self) -> None:
        if not self.try_connection():
            raise RuntimeError("Not connected. Call connect() first.")
        
    # ---------------- COLLECTION FUNCTIONS ---------------
    def is_exist_collection(self,collection_name:str) -> bool:
        self._ensure_connected()
        return self.client.collection_exists(collection_name=collection_name)
        

    def get_collection_info(self,collection_name: str) :
        if not self.is_exist_collection(collection_name=collection_name):
            return None
        return self.client.get_collection(collection_name=collection_name)

    def delete_collection(self,collection_name:str) -> bool :
        if self.is_exist_collection(collection_name=collection_name):
            _ = self.client.delete_collection(collection_name=collection_name)
            return True
        self.logger.error("Collection Name Isn't Exist !!")
        return False

    def get_all_collections(self) -> list :
        self._ensure_connected()
        response = self.client.get_collections()
        names = [c.name for c in response.collections]
        return names

    def create_collection(self,collection_name:str,vector_size:int,distance_method:str) -> bool :
        if not self.is_exist_collection(collection_name=collection_name): 
            _ = self.client.create_collection(
                collection_name=collection_name,
                vectors_config=models.VectorParams(size=vector_size, distance=models.Distance[distance_method.upper()])
                )
            return True
        self.logger.error("Error in creating collection : There is another Collection with the Same Name")
        return False

    # ---------------- RECORDS FUNCTIONS ---------------
    def insert_one_record(self,collection_name:str,text:str,vector:list[float],metadata:dict|None=None,record_id:str|None=None):
        if not self.is_exist_collection(collection_name):
            self.logger.error("Can't insert: collection '%s' doesn't exist.", collection_name)
            return False
        try:
            self.client.upsert(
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


    def insert_many_records(self,collection_name:str,texts:list[str],
                            vectors:list[list[float]],metadatas: list[dict] | None = None,
                            record_ids:list[str]|None=None,batch_size: int = 64) -> bool:
        if not self.is_exist_collection(collection_name):
            self.logger.error("Can't insert: collection '%s' doesn't exist.", collection_name)
            return False

        len_texts = len(texts)
        metadatas = metadatas if metadatas is not None else [{} for _ in range(len_texts)]
        record_ids = record_ids if record_ids is not None else [None] * len_texts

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
                self.client.upsert(collection_name=collection_name, points=points)
        except Exception as e:
            self.logger.error("Error while inserting batch: %s", e)
            return False
        return True

    def search_by_vector(self, collection_name: str, query_vector: list[float], top_k: int = 5):
        self._ensure_connected()
        return self.client.search(
            collection_name=collection_name,
            query_vector=query_vector,
            limit=top_k,
        )