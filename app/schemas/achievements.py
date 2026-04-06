from pydantic import BaseModel
from datetime import date

class AchievementCreate(BaseModel):
    userId: int
    achievementName: str
    date: date

class AchievementUpdate(BaseModel):
    id: int
    userId: int
    achievementName: str
    date: date

