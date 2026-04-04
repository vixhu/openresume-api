from pydantic import BaseModel
from datetime import date

class AchievementCreate(BaseModel):
    userId: int
    achivementName: str
    date: date

class AchievementUpdate(BaseModel):
    id: int
    userId: int
    achivementName: str
    date: date

