from enum import Enum

class ResponseSignal(Enum):
    FILE_UPLOADED_SUCCESS = "file_uploaded_successfully"
    FILE_UPLOADED_FAILD = "file_uploaded_faild"
    FILE_SIZE_EXCEEDS_LIMIT = "file_size_exceeds_limit"
    FILE_TYPE_NOT_ALLOWED = "file_type_not_allowed"
    FILE_VALIDATED_SUCCESSFULLY = "file_validated_successfully"
    FILE_VALIDATED_FAILD = "file_validated_faild"
    FILE_EMPTY = "file_is_empty"
    FILE_CHUNCK_SUCCESSFULLY = "file_chunck_successfully"
    FILE_CHUNCK_FAILD = "file_chunck_faild"
    FILE_ALREADY_CHUNCKED = "file_already_chunked"

    CHUNK_NOT_FOUND = "chunk_not_found"
    ASSET_NOT_FOUND = "asset_not_found"
    ASSET_NAME_NOT_FOUND = "asset_name_not_found"
    PROJECT_NOT_FOUND = "project_not_found"
    