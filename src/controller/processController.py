from .baseController import BaseController
from fastapi import status
from fastapi.responses import JSONResponse
from langchain_community.document_loaders import TextLoader , PyPDFLoader , Docx2txtLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from model import FileExtension,ResponseSignal

class ProcessController(BaseController):
    def __init__(self):
        super().__init__()

    def get_text_loader(self, asset_name: str):
        project_id = asset_name.split("_")[0]
        file_path = self.get_file_path(project_id,asset_name)
        loader = TextLoader(file_path=file_path)
        return loader
    
    def get_pdf_loader(self, asset_name: str):
        project_id = asset_name.split("_")[0]
        file_path = self.get_file_path(project_id,asset_name)
        loader = PyPDFLoader(file_path=file_path)
        return loader

    def get_docx_loader(self, asset_name: str):
        project_id = asset_name.split("_")[0]
        file_path = self.get_file_path(project_id,asset_name)
        loader = Docx2txtLoader(file_path=file_path)
        return loader

    def load_file_content(self,asset_name: str):
        file_extention = self.get_file_exetension(file_name=asset_name)
        if file_extention == FileExtension.TXT.value :
            loaded_file = self.get_text_loader(asset_name=asset_name).load()
        elif file_extention == FileExtension.PDF.value:
            loaded_file = self.get_pdf_loader(asset_name=asset_name).load()
        elif file_extention == FileExtension.DOCX.value:
            loaded_file = self.get_docx_loader(asset_name=asset_name).load()
        return loaded_file
    
    def chunk_file(self,asset_name: str,chunk_size: int,chunk_overlap: int):
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            length_function=len,
            is_separator_regex=False,
        )
        loaded_file=self.load_file_content(asset_name=asset_name)
        docs = text_splitter.split_documents(loaded_file)
        if not docs:
            is_valid = False
            message = ResponseSignal.FILE_EMPTY.value
            docs = None
            return docs ,is_valid , message
        is_valid = True
        message =  ResponseSignal.FILE_CHUNCK_SUCCESSFULLY.value
        return docs , is_valid , message

    def get_chunk_file_content_and_metadata(self,asset_name: str,chunk_size: int,chunk_overlap: int):
        docs,is_valid,message = self.chunk_file(asset_name=asset_name,chunk_size=chunk_size,chunk_overlap=chunk_overlap)
        if is_valid :
            docs_content = [doc.page_content for doc in docs]
            docs_metadata = [doc.metadata for doc in docs]
            return docs_content,docs_metadata
        return message