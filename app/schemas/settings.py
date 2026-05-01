from pydantic import BaseModel, EmailStr
from typing import Optional

class UpdateUsernameRequest(BaseModel):
    username: str

class UpdateEmailRequest(BaseModel):
    email: EmailStr

class UpdatePasswordRequest(BaseModel):
    password: str

class UpdateFirstNameRequest(BaseModel):
    firstname: str

class UpdateLastNameRequest(BaseModel):
    lastname: str

class SettingsResponse(BaseModel):
    username: str
    email: EmailStr
    firstname: str
    lastname: str
    profile_image_url: Optional[str] = None
    avatar_type: Optional[str] = None
