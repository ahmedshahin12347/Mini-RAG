from fastapi import UploadFile
from helper import Settings
import os

class BaseController:
    def __init__(self):
        self.app_settings = Settings.get_settings()

    def get_file_dir(self,project_id:str, file :UploadFile):
        dir_path = os.path.join(self.app_settings.FILE_UPLOAD_DIR,project_id)
        if not os.path.exists(dir_path):
            os.makedirs(dir_path)
        return dir_path
        
