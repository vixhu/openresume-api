from typing import Optional
from pydantic import BaseModel

class ProfileCreate(BaseModel):
    mobile: Optional[str] = None  
    githubURL: Optional[str] = None
    linkedinURL: Optional[str] = None
    twitterURL: Optional[str] = None
    behanceURL: Optional[str] = None

class ProfileUpdate(BaseModel):
    id: int
    mobile: Optional[str] = None  
    githubURL: Optional[str] = None
    linkedinURL: Optional[str] = None
    twitterURL: Optional[str] = None
    behanceURL: Optional[str] = None
