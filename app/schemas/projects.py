from pydantic import BaseModel, HttpUrl
from datetime import date
from typing import Optional

class ProjectCreate(BaseModel):
    projectName: str
    projectURL: Optional[HttpUrl] = None
    description: str
    fromDate: date
    toDate: Optional[date] = None

class ProjectUpdate(BaseModel):
    userId: int
    projectName: str
    projectURL: Optional[HttpUrl] = None
    description: str
    fromDate: date
    toDate: Optional[date] = None
