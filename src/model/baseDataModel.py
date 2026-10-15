from helper import get_settings
from pymongo import IndexModel
class BaseDataModel:
    def __init__(self,mongodb_client):
        self.mongodb_client = mongodb_client
        self.app_settings = get_settings()
    
    async def check_or_create_collection(self,collection_name :str,indexes:list[IndexModel]):
        if collection_name not in await self.mongodb_client.list_collection_names():
            self.collection = await self.mongodb_client.create_collection(collection_name)
            await self.collection.create_indexes(indexes)
            return self.collection
        self.collection = self.mongodb_client[collection_name]
        return self.collection
    
    