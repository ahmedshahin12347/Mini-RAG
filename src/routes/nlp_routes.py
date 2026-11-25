from fastapi import APIRouter,Request,status
from fastapi.responses import JSONResponse
from routes.schemes.nlp_scheme import NLPScheme,NLPSearchScheme
from model import ProjectModel,ChunkModel
from model.Enum import ResponseSignal
from controller import NLPController
from helper.configurations import get_settings


nlp_router = APIRouter(
  prefix="/api/v1/nlp/index",tags=["NLP"]  
)


settings = get_settings()


@nlp_router.post("/push/{project_id}")
async def push(project_id: str,body:NLPScheme,request:Request):
  mongodb_client = request.app.state.mongodb_client
  vectordb_client = request.app.state.vectordb_client
  generation_client = request.app.state.generation_client
  embedding_client = request.app.state.embedding_client

  project_model= await ProjectModel.initialize_model(mongodb_client=mongodb_client)
  chunk_model= await ChunkModel.initialize_model(mongodb_client=mongodb_client)
  nlp_controller = NLPController(settings=settings,vectordb_client=vectordb_client,generation_client=generation_client,embedding_client=embedding_client)
  
  project = await project_model.get_project_by_id(project_id=project_id)
  if project is None:
    return JSONResponse(status_code=status.HTTP_404_NOT_FOUND,
                        content={"message": ResponseSignal.PROJECT_NOT_FOUND.value},
                        )
  filters = {"chunk_project_id":project.id}
  total_pages = await chunk_model.calc_total_pages(filters=filters)
  if total_pages == 0: 
    return JSONResponse(status_code=status.HTTP_404_NOT_FOUND,
                        content={"message": ResponseSignal.CHUNK_NOT_FOUND.value},
                        )
  total_chunks_indexed = 0
  for page in range(1,total_pages+1):
    chunks = await chunk_model.get_chunks_by(filters=filters,page_no=page)
    is_indexed = await nlp_controller.index_into_vector_db(project=project,chunks=chunks,do_reset=body.do_reset and (page == 1))
    if is_indexed is False:
      return JSONResponse(status_code=status.HTTP_502_BAD_GATEWAY,
                          content={"message": ResponseSignal.PROJECT_CHUNKS_INDEXED_UNSUCCESSFULLY.value,
                                    "details":f"Error in page {page}",
                                    "chunks_indexed": total_chunks_indexed}
                          )
    total_chunks_indexed += len(chunks)

  return JSONResponse(status_code=status.HTTP_200_OK,
                        content={"message": ResponseSignal.PROJECT_CHUNKS_INDEXED_SUCCESSFULLY.value,
                                 "total_chunks_indexed":total_chunks_indexed}

                        )
  

@nlp_router.get("/info/{project_id}")
async def info(project_id: str,request:Request):
  mongodb_client = request.app.state.mongodb_client
  vectordb_client = request.app.state.vectordb_client
  generation_client = request.app.state.generation_client
  embedding_client = request.app.state.embedding_client
  project_model = await ProjectModel.initialize_model(mongodb_client=mongodb_client)
  project = await project_model.get_project_by_id(project_id=project_id)
  if project is None:
    return JSONResponse(status_code=status.HTTP_404_NOT_FOUND,
                        content={"message": ResponseSignal.PROJECT_NOT_FOUND.value},
                        )
  nlp_controller = NLPController(settings=settings,vectordb_client=vectordb_client,generation_client=generation_client,embedding_client=embedding_client)
  collection_info: dict | None = await nlp_controller.get_vectordb_collection_info(project_id=project_id)

  if collection_info is None:
    return JSONResponse(status_code=status.HTTP_404_NOT_FOUND,
                        content={"message": ResponseSignal.COLLECTION_NOT_FOUND_IN_VECTOR_DB.value,
                                  "info": {}}
                        )
  return JSONResponse(status_code=status.HTTP_200_OK,
                        content={"message": ResponseSignal.PROJECT_INFO_SUCCESSFULLY.value,
                                 "info": collection_info}
                        )
  
  
@nlp_router.post("/search/{project_id}")
async def search(project_id: str,body: NLPSearchScheme,request:Request): 
  settings = get_settings()
  mongodb_client = request.app.state.mongodb_client
  vectordb_client = request.app.state.vectordb_client
  generation_client = request.app.state.generation_client
  embedding_client = request.app.state.embedding_client
  
  project_model= await ProjectModel.initialize_model(mongodb_client=mongodb_client)
  project = await project_model.get_project_by_id(project_id=project_id)
  if project is None:
    return JSONResponse(status_code=status.HTTP_404_NOT_FOUND,
                        content={"message": ResponseSignal.PROJECT_NOT_FOUND.value},
                        )
  nlp_controller = NLPController(settings=settings,vectordb_client=vectordb_client,generation_client=generation_client,embedding_client=embedding_client)
  is_success,status_code,message,retrieved_docs = await nlp_controller.search_into_vector_db(project_id=project_id,search_query=body.search_query,limit=body.limit)

  if is_success is False :
    return JSONResponse(status_code=status_code,
                        content={"message": message}
                        )
  return JSONResponse(status_code=status_code,
                        content={"message": message,
                                 "retrieved_docs": retrieved_docs}
                        )
  
@nlp_router.post("/generate/{project_id}")
async def generate_response(project_id: str,body: NLPSearchScheme,request:Request): 
    settings = get_settings()
    language = settings.LLM_LANGUAGE
    mongodb_client = request.app.state.mongodb_client
    vectordb_client = request.app.state.vectordb_client
    generation_client = request.app.state.generation_client
    embedding_client = request.app.state.embedding_client
    
    project_model= await ProjectModel.initialize_model(mongodb_client=mongodb_client)
    project = await project_model.get_project_by_id(project_id=project_id)
    if project is None:
        return JSONResponse(status_code=status.HTTP_404_NOT_FOUND,
                            content={"message": ResponseSignal.PROJECT_NOT_FOUND.value},
                            )
    nlp_controller = NLPController(settings=settings,vectordb_client=vectordb_client,generation_client=generation_client,embedding_client=embedding_client)
    is_success,status_code,message,answer = await nlp_controller.answer_rag_query(project_id=project_id,query=body.search_query,language=language)
    
    if is_success is False :
        return JSONResponse(status_code=status_code,
                            content={"message": message}
                            )

    return JSONResponse(status_code=status_code,
                        content={"message": message,
                                    "answer": answer}
                        )