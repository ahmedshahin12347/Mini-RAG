import pydantic

class DataScheme(pydantic.BaseModel):
    chunk_size: int | None = 500
    chunk_overlap: int | None = 100
    project_name : str | None = None
    asset_name:str | None = None
    do_reset: bool | None = 0
        