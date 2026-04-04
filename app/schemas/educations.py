from pydantic import BaseModel
from datetime import date
from typing import Optional


class Education(BaseModel):
    userId: int
    degreeName: str
    stream: str
    university: str
    fromDate: date
    toDate: Optional[date] = None
    cgpa: Optional[float] = None

class EducationUpdate(BaseModel):
    id: int
    userId: int
    degreeName: str
    stream: str
    university: str
    fromDate: date
    toDate: Optional[date] = None
    cgpa: Optional[float] = None
