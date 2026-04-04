from pydantic import BaseModel, HttpUrl
from typing import Optional

class CertificationCreate(BaseModel):
    userId: int
    courseName: str
    issuedBy: str
    certificateURL: Optional[HttpUrl] = None

class CertificationUpdate(BaseModel):
    id: int
    userId: int
    courseName: str
    issuedBy: str
    certificateURL: Optional[HttpUrl] = None
