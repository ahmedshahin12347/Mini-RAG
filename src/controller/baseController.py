from fastapi import UploadFile
from helper import get_settings
from pathlib import Path
import os

class BaseController:
    def __init__(self):
        self.app_settings = get_settings()
        self.src_dir = Path(__file__).resolve().parents[1]


    def get_file_dir(self,project_name:str):
        dir_path = os.path.join(self.app_settings.FILE_UPLOAD_DIR,project_name)
        if not os.path.exists(dir_path):
            os.makedirs(dir_path)
        return dir_path

    def get_file_path(self,project_name:str, file_name :str):
        dir_path = self.get_file_dir(project_name)
        return os.path.join(dir_path,file_name)

    def get_file_exetension(self,file_name: str)->str : 
        file_extention = Path(file_name).suffix
        return file_extention

    def get_or_create_path(self, relative_path: str) -> Path:
        full_path = self.src_dir / relative_path.lstrip("/\\")
        full_path.mkdir(parents=True, exist_ok=True)
        return full_path

