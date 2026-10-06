import pydantic
class DataScheme(pydantic.BaseModel):
    chunk_size: int | None = 500
    chunk_overlap: int | None = 100
    file_id:str
    do_reset: bool | None = 0
        