from abc import ABC, abstractmethod
from .VectordbEnum import DistanceMetricEnum
from model import RetrievedDocument

class InterfaceVectorDB(ABC):
    @abstractmethod
    def connect(self, conn_path: str):
        pass

    @abstractmethod
    def disconnect(self):
        pass

    @abstractmethod
    def try_connection(self) -> bool:
        pass

    @abstractmethod
    def is_exist_collection(self, collection_name: str) -> bool:
        pass

    @abstractmethod
    def get_collection_info(self, collection_name: str):
        pass

    @abstractmethod
    def delete_collection(self, collection_name: str) -> bool:
        pass

    @abstractmethod
    def get_all_collections(self) -> list:
        pass

    @abstractmethod
    def create_collection(
        self, collection_name: str, vector_size: int, 
        distance_method: DistanceMetricEnum = DistanceMetricEnum.COSINE.value) -> bool:
        pass

    @abstractmethod
    def insert_one_record(self,collection_name:str,text:str,vector:list[float],record_id:str,metadata:dict|None=None):
        pass

    @abstractmethod
    def insert_many_records(self,collection_name:str,texts:list[str],
                            vectors:list[list[float]],record_ids:list[str],
                            metadatas: list[dict] | None = None,batch_size: int = 64) -> bool:
        pass

    @abstractmethod
    def search_by_vector(
        self, collection_name: str, query_vector: list[float], limit: int = 5
    )-> list[RetrievedDocument]:
        pass
