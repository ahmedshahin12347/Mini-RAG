from fastapi import UploadFile
from helper import Settings
from pathlib import Path
import os

class BaseController:
    def __init__(self):
        self.app_settings = Settings.get_settings()

    def get_file_dir(self,project_id:str):
        dir_path = os.path.join(self.app_settings.FILE_UPLOAD_DIR,project_id)
        if not os.path.exists(dir_path):
            os.makedirs(dir_path)
        return dir_path

    def get_file_path(self,project_id:str, file_name :str):
        dir_path = self.get_file_dir(project_id)
        return os.path.join(dir_path,file_name)

    def get_file_exetension(self,file_name: str)->str : 
        file_extention = Path(file_name).suffix
        return file_extention
