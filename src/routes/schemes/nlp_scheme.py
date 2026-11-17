from pydantic import BaseModel,Field
class NLPScheme(BaseModel):
    do_reset: bool = Field(default=False)
        

class NLPSearchScheme(BaseModel):
    search_query: str = Field(...,min_length=1)
    limit: int= Field(default=5, ge=1, le=100)
