from pydantic import BaseModel
from datetime import date

class AchievementCreate(BaseModel):
    user_id: int
    achievement_name: str
    date: date

class AchievementCreateResponse(BaseModel):
    user_id: int
    achievement_name: str
    date: date

class AchievementUpdate(BaseModel):
    id: int
    user_id: int
    achievement_name: str
    date: date

class AchievementUpdateResponse(BaseModel):
    user_id: int
    achievement_name: str
    date: date