from pydantic import BaseModel
from datetime import date
from typing import Optional

class ExperienceCreate(BaseModel):
    company: str
    jobRole: str
    description: str
    fromDate: date
    toDate: Optional[date]
    location: Optional[str]

class ExperienceUpdate(BaseModel):
    userId: int
    jobRole: str
    company: str
    description: Optional[str] = None
    fromDate: date
    toDate: Optional[date] = None
    location: str


