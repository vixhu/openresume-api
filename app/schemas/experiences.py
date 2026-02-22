from pydantic import BaseModel
from datetime import date
from typing import Optional


class ExperienceCreate(BaseModel):
    user_id: int
    job_role: str
    company: str
    description: Optional[str] = None
    from_date: date
    to_date: Optional[date] = None
    location: str

class ExperienceCreateResponse(BaseModel):
    user_id: int
    job_role: str
    company: str
    description: Optional[str]
    from_date: date
    to_date: Optional[date]
    location: str

class ExperienceUpdate(BaseModel):
    id: int
    user_id: int
    job_role: str
    company: str
    description: Optional[str] = None
    from_date: date
    to_date: Optional[date] = None
    location: str

class ExperienceUpdateResponse(BaseModel):
    user_id: int
    job_role: str
    company: str
    description: Optional[str]
    from_date: date
    to_date: Optional[date]
    location: str
