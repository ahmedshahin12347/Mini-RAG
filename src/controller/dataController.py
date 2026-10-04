
from fastapi import UploadFile, status
from fastapi.responses import JSONResponse 

from .baseController import BaseController
from model import ResponseSignal

class DataController(BaseController):
    def __init__(self):
        super().__init__()

    def validate_file(self, file: UploadFile ):
        # Validate the file type and size
        if file.content_type not in self.app_settings.FILE_ALLOWED_TYPES:
            return False , ResponseSignal.FILE_TYPE_NOT_ALLOWED.value

        if file.size > (self.app_settings.FILE_MAX_SIZE_MB * (1024 * 1024)):
            return False , ResponseSignal.FILE_SIZE_EXCEEDS_LIMIT.value

        return True , ResponseSignal.FILE_UPLOADED_SUCCESS.value 

