from pydantic import BaseModel, HttpUrl
from datetime import date
from typing import Optional


class Project(BaseModel):
    userId: int
    name: str
    url: Optional[HttpUrl] = None
    description: str
    fromDate: date
    toDate: Optional[date] = None

class ProjectCreateResponse(BaseModel):
    user_id: int
    project_name: str
    project_url: Optional[HttpUrl] = None
    description: str
    from_date: date
    to_date: Optional[date] = None

class ProjectUpdate(BaseModel):
    id: int
    user_id: int
    project_name: str
    project_url: Optional[HttpUrl] = None
    description: str
    from_date: date
    to_date: Optional[date] = None

class ProjectUpdateResponse(BaseModel):
    user_id: int
    project_name: str
    project_url: Optional[HttpUrl] = None
    description: str
    from_date: date
    to_date: Optional[date] = None