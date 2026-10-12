from helper import get_settings
class BaseDataModel:
    def __init__(self,mongodb_client):
        self.mongodb_client = mongodb_client
        self.app_settings = get_settings()
    