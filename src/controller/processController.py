from .baseController import BaseController
from langchain_community.document_loaders import TextLoader , PyPDFLoader , Docx2txtLoader
from model import FileExtension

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

    def load_file_content(self,file_id:str):
        file_extention = self.get_file_exetension(file_name=file_id)
        if file_extention == FileExtension.TXT.value :
            docs = self.get_text_loader(file_id=file_id).load()
        elif file_extention == FileExtension.PDF.value:
            docs = self.get_pdf_loader(file_id=file_id).load()
        elif file_extention == FileExtension.DOCX.value:
            docs = self.get_docx_loader(file_id=file_id).load()
        return docs
    
