from pydantic import BaseModel,Field

class RetrievedDocument(BaseModel):
    
    text : str = Field(...,min_length=1)
    score :float = Field(...,ge=0,le=1)
