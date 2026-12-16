
from fastapi import UploadFile
import aiofiles
import os,random,re,string
from pathlib import Path

from .baseController import BaseController
from model import ResponseSignal


class DataController(BaseController):
    def __init__(self):
        super().__init__()

    def validate_file(self, file :UploadFile ) -> tuple[bool, str]:
        # Validate the file type and size
        if file.content_type not in self.app_settings.FILE_ALLOWED_TYPES:
            return False , ResponseSignal.FILE_TYPE_NOT_ALLOWED.value

        if file.size > (self.app_settings.FILE_MAX_SIZE_MB * (1024 * 1024)):
            return False , ResponseSignal.FILE_SIZE_EXCEEDS_LIMIT.value
        if file.size == 0:
            return False , ResponseSignal.FILE_EMPTY.value
        
        return True , ResponseSignal.FILE_VALIDATED_SUCCESSFULLY.value

    def clean_file_name(self ,project_name :str, file :UploadFile , num_of_letters :int=10) -> str:
        random_string = ''.join(random.choices(string.ascii_letters + string.digits, k=num_of_letters))
        file_extention = self.get_file_exetension(file.filename)
        processed_file_name = re.sub(r'[^\w]', '', Path(file.filename).stem )
        clean_file_name = project_name + "_" + random_string + "_" + processed_file_name + file_extention
        return clean_file_name

    async def upload_files(self,project_name :str, file :UploadFile) -> tuple[bool ,str ,str | None]:
        dir_path = self.get_file_dir(project_name=project_name)
        file_name = self.clean_file_name(project_name=project_name , file=file)

        file_path = self.get_file_path(project_name=project_name,file_name=file_name)
        while os.path.exists(file_path):
            file_name = self.clean_file_name(project_name , file)
            file_path = os.path.join(dir_path,file_name)

        try :
            async with aiofiles.open(file_path, mode="wb") as f:
                while chunk := await file.read(int(self.app_settings.FILE_CHUNK_SIZE_MB*1024*1024)):
                    await f.write(chunk)
            return True , ResponseSignal.FILE_UPLOADED_SUCCESS.value,file_name
        except Exception as e:
            return False , ResponseSignal.FILE_UPLOADED_FAILD.value,None
