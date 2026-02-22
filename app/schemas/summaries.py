from pydantic import BaseModel

class SummaryCreate(BaseModel):
    summary: str

class SummaryCreateResponse(BaseModel):
    summary: str

class SummaryUpdate(BaseModel):
    id: int
    summary: str

class SummaryUpdateResponse(BaseModel):
    summary: str

