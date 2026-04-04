from datetime import date

from pydantic import BaseModel

class UserCreate(BaseModel):
    username: str
    firstname: str
    lastname: str
    summary: str
    degreeName: str
    stream: str
    university: str
    educationFromDate: str
    educationToDate: str
    cgpa: str
    company:str
    jobRole: str
    experienceDescription: str
    experienceFromDate: date
    experienceToDate: date
    location: str
    projectName: str
    projectURL: str
    projectDescription: str
    projectFromDate: date
    projectToDate: date
    skill: str
    achievementName: str
    achievementDate: date
    courseName: str
    issuedBy: str
    certificateURL: str
    mobile: int
    githubURL: str
    linkedinURL: str
    twitterURL: str
    behanceURL: str  
    email: str
    password: str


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