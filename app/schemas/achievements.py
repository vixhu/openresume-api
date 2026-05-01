import datetime
from pydantic import BaseModel

class AchievementCreate(BaseModel):
    achievementName: str
    date: datetime.date

class AchievementUpdate(BaseModel):
    userId: int
    achievementName: str
    date: datetime.date


