from pydantic import BaseModel
from datetime import date
from typing import Optional

class ExperienceCreate(BaseModel):
    userId: int
    company: str
    jobRole: str
    description: str
    fromDate: date
    toDate: Optional[date]
    location: Optional[str]

class ExperienceUpdate(BaseModel):
    id: int
    userId: int
    jobRole: str
    company: str
    description: Optional[str] = None
    fromDate: date
    toDate: Optional[date] = None
    location: str


