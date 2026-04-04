from pydantic import BaseModel, HttpUrl
from datetime import date
from typing import Optional


class ProjectCreate(BaseModel):
    userId: int
    name: str
    url: Optional[HttpUrl] = None
    description: str
    fromDate: date
    toDate: Optional[date] = None

class ProjectUpdate(BaseModel):
    id: int
    userId: int
    name: str
    url: Optional[HttpUrl] = None
    description: str
    fromDate: date
    toDate: Optional[date] = None
