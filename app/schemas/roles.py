from pydantic import BaseModel

class RoleCreate(BaseModel):
    role_name: str

class RoleCreateResponse(BaseModel):
    role_name: str

class RoleUpdate(BaseModel):
    id: int
    role_name: str

class RoleUpdateResponse(BaseModel):
    role_name: str

