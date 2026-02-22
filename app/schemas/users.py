from pydantic import BaseModel

class UserCreate(BaseModel):
    username: str
    firstname: str
    lastname: str
    email: str
    password: str