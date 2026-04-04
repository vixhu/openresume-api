from pydantic import BaseModel
from datetime import date

class Achievement(BaseModel):
    userId: int
    achivementName: str
    date: date

class AchievementUpdate(BaseModel):
    id: int
    userId: int
    achivementName: str
    date: date

