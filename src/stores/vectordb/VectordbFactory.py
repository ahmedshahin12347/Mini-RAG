from .InterfaceVectorDB import InterfaceVectorDB
from .providers import QdrantdbProvider
from .VectordbEnum import VectordbProvidersEnum
from controller.baseController import BaseController

class VectordbFactory:
    _providers = {
        VectordbProvidersEnum.QDRANT.value: QdrantdbProvider
    }
    
    @classmethod
    def create(cls,config) -> InterfaceVectorDB:
        vectordb_provider = config.VECTORDB_PROVIDER.lower()
        provider_cls = cls._providers.get(vectordb_provider)

        if provider_cls is None:
            valid = [t.value for t in VectordbProvidersEnum]
            raise ValueError(f"Unknown vector DB '{vectordb_provider}'. Valid options: {valid}")
            
            
        base_controler = BaseController()
        conn_path = base_controler.get_or_create_path(config.VECTORDB_CONNECTION_PATH)

        provider = provider_cls()
        provider.connect(str(conn_path))
        return provider