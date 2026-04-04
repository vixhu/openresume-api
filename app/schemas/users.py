from datetime import date
from typing import List, Optional
from pydantic import BaseModel

class Education(BaseModel):
    degreeName: str
    stream: str
    university: str
    fromDate: date
    toDate: date
    cgpa: str

class Experience(BaseModel):
    company: str
    jobRole: str
    description: str
    fromDate: date
    toDate: date
    location: str


class Project(BaseModel):
    name: str
    url: str
    description: str
    fromDate: date
    toDate: date


class Achievement(BaseModel):
    name: str
    date: date


class Certification(BaseModel):
    courseName: str
    issuedBy: str
    certificateURL: str


class Profiles(BaseModel):
    mobile: Optional[str] = None  
    githubURL: Optional[str] = None
    linkedinURL: Optional[str] = None
    twitterURL: Optional[str] = None
    behanceURL: Optional[str] = None


class ResumeData(BaseModel):
    firstname: str
    lastname: str
    summary: str
    
    educations: List[Education]
    experiences: List[Experience]
    projects: List[Project]
    skills: List[str] 
    achievements: List[Achievement] 
    certifications: List[Certification] 
    profiles: Optional[Profiles] = None 
    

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