from .baseController import BaseController
from fastapi import status
from fastapi.responses import JSONResponse
from langchain_community.document_loaders import TextLoader , PyPDFLoader , Docx2txtLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from model import FileExtension,ResponseSignal

class ProcessController(BaseController):
    def __init__(self):
        super().__init__()

    def get_text_loader(self, file_id: str):
        project_id = file_id.split("_")[0]
        file_path = self.get_file_path(project_id,file_id)
        loader = TextLoader(file_path=file_path)
        return loader
    
    def get_pdf_loader(self, file_id: str):
        project_id = file_id.split("_")[0]
        file_path = self.get_file_path(project_id,file_id)
        loader = PyPDFLoader(file_path=file_path)
        return loader

    def get_docx_loader(self, file_id: str):
        project_id = file_id.split("_")[0]
        file_path = self.get_file_path(project_id,file_id)
        loader = Docx2txtLoader(file_path=file_path)
        return loader

    def load_file_content(self,file_id: str):
        file_extention = self.get_file_exetension(file_name=file_id)
        if file_extention == FileExtension.TXT.value :
            loaded_file = self.get_text_loader(file_id=file_id).load()
        elif file_extention == FileExtension.PDF.value:
            loaded_file = self.get_pdf_loader(file_id=file_id).load()
        elif file_extention == FileExtension.DOCX.value:
            loaded_file = self.get_docx_loader(file_id=file_id).load()
        return loaded_file
    
    def chunk_file(self,file_id: str,chunk_size: int,chunk_overlap: int):
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            length_function=len,
            is_separator_regex=False,
        )
        loaded_file=self.load_file_content(file_id=file_id)
        docs = text_splitter.split_documents(loaded_file)
        if not docs:
            is_valid = False
            message = ResponseSignal.FILE_EMPTY.value
            docs = None
            return docs ,is_valid , message
        is_valid = True
        message =  ResponseSignal.FILE_CHUNCK_SUCCESSFULLY.value
        return docs , is_valid , message
    
    def get_chunk_file_content(self,file_id: str,chunk_size: int,chunk_overlap: int):
        docs,is_valid,message = self.chunk_file(file_id=file_id,chunk_size=chunk_size,chunk_overlap=chunk_overlap)
        if is_valid :
            docs_content = [doc.page_content for doc in docs]
            return docs_content
        return message
    
    def get_chunk_file_metadata(self,file_id: str,chunk_size: int,chunk_overlap: int):
        docs,is_valid,message = self.chunk_file(file_id=file_id,chunk_size=chunk_size,chunk_overlap=chunk_overlap)
        if is_valid :
            docs_metadata = [doc.metadata for doc in docs]
            return docs_metadata
        return message