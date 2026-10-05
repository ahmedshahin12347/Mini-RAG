
from fastapi import UploadFile
import aiofiles
import os
from .baseController import BaseController
from model import ResponseSignal


class DataController(BaseController):
    def __init__(self):
        super().__init__()

    def validate_file(self, file :UploadFile ):
        # Validate the file type and size
        if file.content_type not in self.app_settings.FILE_ALLOWED_TYPES:
            return False , ResponseSignal.FILE_TYPE_NOT_ALLOWED.value

        if file.size > (self.app_settings.FILE_MAX_SIZE_MB * (1024 * 1024)):
            return False , ResponseSignal.FILE_SIZE_EXCEEDS_LIMIT.value
        return True , ResponseSignal.FILE_VALIDATED_SUCCESSFULLY.value

    async def upload_files(self,project_id :str, file :UploadFile) :
        dir_path = self.get_file_dir(project_id , file)
        file_name = project_id + " _ " + file.filename
        file_path = os.path.join(dir_path,file_name)

        try :
            async with aiofiles.open(file_path, mode="wb") as f:
                while chunk := await file.read(int(self.app_settings.FILE_CHUNK_SIZE_MB*1024*1024)):
                    await f.write(chunk)
            return True , ResponseSignal.FILE_UPLOADED_SUCCESS.value
        except Exception as e:
            return False , ResponseSignal.FILE_UPLOAD_FAILED.value 
