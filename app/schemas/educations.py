from pydantic import BaseModel
from datetime import date
from typing import Optional


class EducationCreate(BaseModel):
    user_id: int
    degree_name: str
    stream: str
    university: str
    from_date: date
    to_date: Optional[date] = None
    cgpa: Optional[float] = None


class EducationCreateResponse(BaseModel):
    user_id: int
    degree_name: str
    stream: str
    university: str
    from_date: date
    to_date: Optional[date] = None
    cgpa: Optional[float] = None

class EducationUpdate(BaseModel):
    id: int
    user_id: int
    degree_name: str
    stream: str
    university: str
    from_date: date
    to_date: Optional[date] = None
    cgpa: Optional[float] = None


class EducationUpdateResponse(BaseModel):
    user_id: int
    degree_name: str
    stream: str
    university: str
    from_date: date
    to_date: Optional[date] = None
    cgpa: Optional[float] = None