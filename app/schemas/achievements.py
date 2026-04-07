from pydantic import BaseModel
from datetime import date

class AchievementCreate(BaseModel):
    achievementName: str
    date: date

class AchievementUpdate(BaseModel):
    userId: int
    achievementName: str
    date: date

