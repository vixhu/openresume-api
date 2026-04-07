from pydantic import BaseModel

class SkillCreate(BaseModel):
    skillName: str
