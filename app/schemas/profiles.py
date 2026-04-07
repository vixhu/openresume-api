from typing import Optional
from pydantic import BaseModel

class ProfileCreate(BaseModel):
    mobile: Optional[str] = None  
    githubURL: Optional[str] = None
    linkedinURL: Optional[str] = None
    twitterURL: Optional[str] = None
    behanceURL: Optional[str] = None

class ProfileUpdate(BaseModel):
    userId: int
    mobile: Optional[str] = None  
    githubURL: Optional[str] = None
    linkedinURL: Optional[str] = None
    twitterURL: Optional[str] = None
    behanceURL: Optional[str] = None
