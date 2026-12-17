from fastapi import status
from .baseController import BaseController
from model import Project,Chunk,ProjectModel,ChunkModel
from stores.llm.LLMEnum import EmbeddingTypeEnum
from model.Enum import ResponseSignal
from model import RetrievedDocument
from helper.configurations import Settings
from stores.llm.templates import TemplateParser
from stores.llm.LLMEnum import ProvidersEnum

class NLPController(BaseController):

    def __init__(self,settings:Settings,vectordb_client,generation_client,embedding_client):
        super().__init__()
        self.settings = settings
        self.vectordb_client = vectordb_client
        self.generation_client = generation_client
        self.embedding_client = embedding_client

    def create_collection_name(self,project_name:str):
        collection_name=f"collection_{project_name.strip()}"
        return collection_name

    
    async def index_into_vector_db(self,project:Project,chunks:list[Chunk],do_reset:bool=False):
        #Create Collection Name
        collection_name=self.create_collection_name(project.project_name)
        #Prepare Metadata and Texts From Chuncks
        metadatas = []
        texts = []
        ids = []
        for chunk in chunks:
            metadatas.append({
                "chunk_id": str(chunk.chunk_id),
                "chunk_no": chunk.chunk_no,
                "chunk_project_id": str(chunk.chunk_project_id),
                "chunk_asset_id": chunk.chunk_asset_id,
            })
            texts.append(chunk.chunk_content)
            ids.append(str(chunk.chunk_id))

        #From Texts To vectors Using Embedding Client
        embeddings = [await self.embedding_client.embedd_text(text) for text in texts]
        if embeddings == [] or  None in embeddings : 
            return False
        #Index into Vector DB
        if do_reset : 
            if await self.vectordb_client.is_exist_collection(collection_name):
                await self.vectordb_client.delete_collection(collection_name)
        if not await self.vectordb_client.is_exist_collection(collection_name):
            await self.vectordb_client.create_collection(collection_name,vector_size=self.app_settings.LLM_EMBEDDING_MODEL_SIZE)
        
        is_inserted = await self.vectordb_client.insert_many_records(collection_name=collection_name,texts=texts,
                                                    vectors=embeddings,metadatas=metadatas,
                                                    record_ids=ids)
                                            
        return is_inserted

    async def get_vectordb_collection_info(self,project_name:str):
        # get collection name 
        collection_name = self.create_collection_name(project_name=project_name)
        #get info from Vector db about collection
        is_exist = await self.vectordb_client.is_exist_collection(collection_name=collection_name)
        if not is_exist :
            return None
        info :dict|None = await self.vectordb_client.get_collection_info(collection_name=collection_name)
        return info
        
    async def search_into_vector_db(self,project_name:str,search_query:str,limit:int=5):
        # get collection name 
        collection_name = self.create_collection_name(project_name=project_name)
        #check collection exists in vector db
        is_exist = await self.vectordb_client.is_exist_collection(collection_name=collection_name)
        if not is_exist :
            status_code=status.HTTP_404_NOT_FOUND
            message = ResponseSignal.COLLECTION_NOT_FOUND_IN_VECTOR_DB.value
            return False,status_code,message,None
        # embed search query 
        query_vector = await self.embedding_client.embedd_text(text=search_query,query_embedding_type=EmbeddingTypeEnum.SEARCH_QUERY.value)
        if query_vector is None:
            status_code=status.HTTP_502_BAD_GATEWAY
            message = ResponseSignal.QUERY_EMBED_FAILED.value
            return False,status_code,message,None
        # search in vector db
        retrieved_docs :list[RetrievedDocument] = await self.vectordb_client.search_by_vector(collection_name=collection_name,query_vector=query_vector,limit=limit)
        if not retrieved_docs or len(retrieved_docs)==0:
            status_code=status.HTTP_404_NOT_FOUND
            message = ResponseSignal.SEARCH_FAILED.value
            return False,status_code,message,None
        # create response from search results
        data = [doc.model_dump() for doc in retrieved_docs]
        status_code=status.HTTP_200_OK
        message = ResponseSignal.DATA_FETCH_SUCCESSFULLY.value
        return True,status_code,message,data
        

    async def answer_rag_query(self,project_name:str,query:str,language:str|None = None):
        is_success,status_code,message,retrieved_docs = await self.search_into_vector_db(project_name=project_name,search_query=query)
        if not is_success:
            return False,status_code,message,None
        # get templates from template parser
        template = TemplateParser(language=language)
        # parse all prompts
        docs = [{"num" : i+1 ,"document":doc["text"]} for i,doc in enumerate(retrieved_docs)]
        system_prompt,document_prompt,footer_prompt = template.parse_all_prompt(docs=docs,query=query)
        # Generate full Prompt
        chat_history = [self.generation_client.construct_prompt(prompt=system_prompt,role=self.generation_client.enum.SYSTEM.value)]
        full_prompt = "\n\n".join([document_prompt,footer_prompt])
        #get final response from llm
        answer = await self.generation_client.generate_text(prompt=full_prompt,chat_history=chat_history)
        if not answer:
            message = ResponseSignal.GENERATION_FAILED.value
            status_code = status.HTTP_502_BAD_GATEWAY
            return False,status_code,message,None
        message = ResponseSignal.GENERATION_SUCCESSFULLY.value
        status_code = status.HTTP_200_OK
        return True,status_code,message,answer
            
