from pydantic import BaseModel

class PasswordPolicyCheck(BaseModel):
    password: str
