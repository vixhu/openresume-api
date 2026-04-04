from pydantic import BaseModel

class Summary(BaseModel):
    summary: str

class SummaryUpdate(BaseModel):
    id: int
    summary: str
