from abc import ABC,abstractmethod
from .LLMEnum import EmbeddingTypeEnum

class InterfaceLLM(ABC):
    @abstractmethod
    def set_embedding_model(self , model_embedd_id:str,max_input_size:int):
        pass

    @abstractmethod
    def set_generation_model(self , model_id : str):
        pass

    @abstractmethod
    async def generate_text(self,prompt:str,chat_history:str=None):
        pass

    @abstractmethod
    async def embedd_text(self,text:str,query_embedding_type:EmbeddingTypeEnum|None=None):
        pass

    @abstractmethod
    def construct_prompt(self , prompt):
        pass
