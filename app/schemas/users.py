from typing import List, Optional
from pydantic import BaseModel
from app.schemas.achievements import AchievementCreate
from app.schemas.certifications import CertificationCreate
from app.schemas.educations import EducationCreate
from app.schemas.experiences import ExperienceCreate
from app.schemas.profiles import ProfileCreate
from app.schemas.projects import ProjectCreate
from app.schemas.skills import SkillCreate

class ResumeData(BaseModel):
    firstname: str
    lastname: str
    summary: str
    
    educations: List[EducationCreate]
    experiences: List[ExperienceCreate]
    projects: List[ProjectCreate]
    skills: List[SkillCreate] 
    achievements: List[AchievementCreate] 
    certifications: List[CertificationCreate] 
    profiles: Optional[ProfileCreate] = None 
    
class UserCreate(BaseModel):
    username: str
    email: str
    password: str
    resume: Optional[ResumeData] = None

class UserUpdate(BaseModel):
    id: int
    username: str
    firstname: str
    lastname: str
    email: str
    password: str
