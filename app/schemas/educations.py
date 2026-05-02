from pydantic import BaseModel
from datetime import date
from typing import Optional

class EducationCreate(BaseModel):
    degreeLevel: int
    stream: str
    university: str
    fromDate: date
    toDate: Optional[date] = None
    cgpa: Optional[float] = None

class EducationUpdate(BaseModel):
    userId: int
    degreeLevel: int
    stream: str
    university: str
    fromDate: date
    toDate: Optional[date] = None
    cgpa: Optional[float] = None
