from pydantic import BaseModel

class UserRoleCreate(BaseModel):
    userid: int
    roleid: int

class UserRoleCreateResponse(BaseModel):
    userid: int
    roleid: int

class UserRoleUpdate(BaseModel):
    id: int
    userid: int
    roleid: int
    
class UserRoleUpdateResponse(BaseModel):
    userid: int
    roleid: int

