from pydantic import BaseModel

class UserCreate(BaseModel):
    username: str
    firstname: str
    lastname: str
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