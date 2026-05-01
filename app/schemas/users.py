import datetime
from typing import List, Optional
from pydantic import BaseModel, HttpUrl

# Registration schemas with all fields optional
class EducationRegister(BaseModel):
    degreeLevel: Optional[int] = None
    stream: Optional[int] = None
    university: Optional[int] = None
    fromDate: Optional[datetime.date] = None
    toDate: Optional[datetime.date] = None
    cgpa: Optional[float] = None

class ExperienceRegister(BaseModel):
    company: Optional[str] = None
    jobRole: Optional[str] = None
    description: Optional[str] = None
    fromDate: Optional[datetime.date] = None
    toDate: Optional[datetime.date] = None
    location: Optional[str] = None

class ProjectRegister(BaseModel):
    projectName: Optional[str] = None
    projectURL: Optional[str] = None
    description: Optional[str] = None
    fromDate: Optional[datetime.date] = None
    toDate: Optional[datetime.date] = None

class SkillRegister(BaseModel):
    skillName: Optional[str] = None

class AchievementRegister(BaseModel):
    achievementName: Optional[str] = None
    date: Optional[datetime.date] = None

class CertificationRegister(BaseModel):
    courseName: Optional[str] = None
    issuedBy: Optional[str] = None
    certificateURL: Optional[str] = None

class ProfileRegister(BaseModel):
    mobile: Optional[str] = None
    githubURL: Optional[str] = None
    linkedinURL: Optional[str] = None
    twitterURL: Optional[str] = None
    behanceURL: Optional[str] = None

class ResumeDataRegister(BaseModel):
    firstname: str
    lastname: str
    summary: str
    
    educations: Optional[List[EducationRegister]] = None
    experiences: Optional[List[ExperienceRegister]] = None
    projects: Optional[List[ProjectRegister]] = None
    skills: Optional[List[SkillRegister]] = None
    achievements: Optional[List[AchievementRegister]] = None
    certifications: Optional[List[CertificationRegister]] = None
    profiles: Optional[ProfileRegister] = None
    
class UserCreate(BaseModel):
    username: str
    email: str
    password: str
    resume: ResumeDataRegister

class UserUpdate(BaseModel):
    id: int
    username: str
    firstname: str
    lastname: str
    email: str
    password: str
