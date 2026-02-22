from pydantic import BaseModel, HttpUrl
from typing import Optional

class CertificationCreate(BaseModel):
    user_id: int
    course_name: str
    issued_by: str
    certificate_url: Optional[HttpUrl] = None

class CertificationCreateResponse(BaseModel):
    user_id: int
    course_name: str
    issued_by: str
    certificate_url: Optional[HttpUrl] = None

class CertificationUpdate(BaseModel):
    id: int
    user_id: int
    course_name: str
    issued_by: str
    certificate_url: Optional[HttpUrl] = None

class CertificationUpdateResponse(BaseModel):
    user_id: int
    course_name: str
    issued_by: str
    certificate_url: Optional[HttpUrl] = None