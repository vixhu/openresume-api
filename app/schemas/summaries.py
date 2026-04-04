from pydantic import BaseModel

class Summary(BaseModel):
    summary: str

class SummaryCreateResponse(BaseModel):
    summary: str

class SummaryUpdate(BaseModel):
    id: int
    summary: str

class SummaryUpdateResponse(BaseModel):
    summary: str

