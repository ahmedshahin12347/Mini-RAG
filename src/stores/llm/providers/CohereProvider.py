from ..InterfaceLLM import InterfaceLLM
import cohere
import logging
from ..LLMEnum import CohereEnum,EmbeddingTypeEnum



class CohereProvider(InterfaceLLM):
    def __init__(self, api_key: str, generation_model: str = None,
                 embedding_model: str = None, max_input_size: int = 8000,enum=CohereEnum):
        self.client = cohere.AsyncClientV2(api_key=api_key)
        self.generation_model = generation_model
        self.embedding_model = embedding_model
        self.max_input_size = max_input_size
        self.enum = enum
        self.logger = logging.getLogger(__name__)


    def set_generation_model(self, generation_model: str):
        self.generation_model = generation_model

    def set_embedding_model(self, embedding_model: str, max_input_size: int):
        self.embedding_model = embedding_model
        self.max_input_size = max_input_size
        self.enum = CohereEnum

    def process_text(self, text: str):
        return text.strip()

    def construct_prompt(self, prompt: str,role:str=None):
        return {"role": role if role!=None else self.enum.USER.value,
                "content": self.process_text(prompt)}

    async def generate_text(self, prompt: str, chat_history: list = None):
        if not self.generation_model:
            self.logger.error("Generation model is not set")
            return None

        messages = list(chat_history or [])
        messages.append(self.construct_prompt(prompt))

        try:
            response = await self.client.chat(
                model=self.generation_model,
                messages=messages,
            )
        except Exception as e:
            self._handle_error(e)
            return None

        if not response or not response.message or not response.message.content:
            self.logger.error("Empty response from Cohere")
            return None

        return response.message.content[0].text

    async def embedd_text(self, text: str,query_embedding_type:str=EmbeddingTypeEnum.SEARCH_DOCUMENT.value):
        if not self.embedding_model:
            self.logger.error("Embedding model is not set")
            return None

        try:
            response = await self.client.embed(
                model=self.embedding_model,
                texts=[self.process_text(text)[: self.max_input_size]],
                input_type=query_embedding_type,
                embedding_types=["float"]
            )
        except Exception as e:
            self._handle_error(e)
            return None

        if not response or not response.embeddings or not response.embeddings.float_:
            self.logger.error("Empty embedding response from Cohere")
            return None

        return response.embeddings.float_[0]

    def _handle_error(self, e: Exception):
        status = getattr(e, "status_code", None)
        if status in (401, 403):
            self.logger.error("Invalid API key")
        elif status == 429:
            self.logger.error("Rate limit reached")
        else:
            self.logger.error("Unexpected Cohere error: %s", e)