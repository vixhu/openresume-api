from pydantic import BaseModel

class SkillCreate(BaseModel):
    user_id: int
    skill_name: str

class SkillCreateResponse(BaseModel):
    user_id: int
    skill_name: str