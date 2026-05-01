import datetime
from typing import Optional
from pydantic import BaseModel

class ResumeDataRegister(BaseModel):
    firstname: str
    lastname: str
    summary: str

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

