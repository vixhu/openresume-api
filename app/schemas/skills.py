from pydantic import BaseModel

class SkillCreate(BaseModel):
    userId: int
    skillName: str
