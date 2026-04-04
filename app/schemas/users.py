from datetime import date
from typing import List, Optional
from pydantic import BaseModel
from app.schemas.achievements import Achievement
from app.schemas.certifications import Certification
from app.schemas.educations import Education
from app.schemas.experiences import ExperienceCreate
from app.schemas.projects import Project
from app.schemas.profiles import Profile

class ResumeData(BaseModel):
    firstname: str
    lastname: str
    summary: str
    
    educations: List[Education]
    experiences: List[ExperienceCreate]
    projects: List[Project]
    skills: List[str] 
    achievements: List[Achievement] 
    certifications: List[Certification] 
    profiles: Optional[Profile] = None 
    

class UserCreate(BaseModel):
    username: str
    email: str
    password: str
    resume: Optional[ResumeData] = None


class UserResponse(BaseModel):
    username: str
    firstname: str
    lastname: str
    email: str

class UserUpdate(BaseModel):
    id: int
    username: str
    firstname: str
    lastname: str
    email: str
    password: str

class UserUpdateResponse(BaseModel):
    username: str
    firstname: str
    lastname: str
    email: str