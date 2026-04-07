from pydantic import BaseModel
from datetime import date
from typing import Optional

class EducationCreate(BaseModel):
    degreeLevel: int
    stream: int
    university: int
    fromDate: date
    toDate: Optional[date] = None
    cgpa: Optional[float] = None

class EducationUpdate(BaseModel):
    userId: int
    degreeLevel: int
    stream: int
    university: int
    fromDate: date
    toDate: Optional[date] = None
    cgpa: Optional[float] = None
