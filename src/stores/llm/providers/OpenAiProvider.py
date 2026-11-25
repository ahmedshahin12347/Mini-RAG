from ..InterfaceLLM import InterfaceLLM
from openai import AsyncOpenAI,AuthenticationError, RateLimitError, APIConnectionError
import logging
from stores.llm.LLMEnum import OpenAIEnum

class OpenAiProvider(InterfaceLLM):
    def __init__(self,api_key:str,generation_model: str =None,embedding_model: str=None, max_input_size: int = 8000,base_url:str=None,enum=OpenAIEnum):
        self.client = AsyncOpenAI(api_key=api_key,base_url=base_url)
        self.generation_model = generation_model
        self.embedding_model = embedding_model
        self.max_input_size = max_input_size
        self.enum = enum
        self.logger = logging.getLogger(__name__)

    def set_generation_model(self , generation_model:str):
        self.generation_model = generation_model

    def set_embedding_model(self , embedding_model:str,max_input_size:int):
        self.embedding_model = embedding_model
        self.max_input_size = max_input_size
    
    def process_text(self,text:str):
        return text.strip()
    
    async def generate_text(self,prompt:str,chat_history:list=None):
        if not self.generation_model :
            self.logger.error("Error in Model Generation ID")
            return None

        messages = list(chat_history or [])
        messages.append(self.construct_prompt(prompt=prompt))
        try : 
            response  = await self.client.responses.create(model=self.generation_model,input=messages)
        except Exception as e:
            self._handle_error(e)
            return None

        if not response or not response.output_text : 
            self.logger.error("Error in Response From OpenAI")
            return None
        
        return response.output_text

    async def embedd_text(self, text: str,query_embedding_type:str|None=None):
        if not self.embedding_model:
            self.logger.error("Embedding model is not set")
            return None

        try:
            response = await self.client.embeddings.create(
                model=self.embedding_model,
                input=self.process_text(text)[: self.max_input_size],
            )
        except Exception as e:
            self._handle_error(e)
            return None

        if not response or not response.data:
            self.logger.error("Empty embedding response from OpenAI")
            return None
        return response.data[0].embedding

    def construct_prompt(self,prompt:str,role:str=None):
        return {"role" :role if role!=None else self.enum.USER.value,
                "content": self.process_text(prompt)}

    def _handle_error(self, e: Exception):
        if isinstance(e, AuthenticationError):
            self.logger.error("Invalid API key")
        elif isinstance(e, RateLimitError):
            self.logger.error("Rate limit reached")
        elif isinstance(e, APIConnectionError):
            self.logger.error("Could not connect to the LLM server")
        else:
            self.logger.error("Unexpected OpenAI error: %s", e)
