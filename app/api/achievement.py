from fastapi import APIRouter, Depends
from app.schemas.achievements import AchievementCreate, AchievementUpdate
from app.services.token_service import oauth2_scheme
from app.services.profile_service import ProfileService, get_profile_service

router = APIRouter(prefix="/achievement", tags=["Achievements API"])

@router.post("/achievements")
def add_achievement(achievement: AchievementCreate, token: str = Depends(oauth2_scheme), profile_service: ProfileService = Depends(get_profile_service)):
    return profile_service.add_achievement(achievement, token)

@router.put("/achievements/{achievement_id}")
def update_achievement(achievement_id, achievement: AchievementUpdate, token: str = Depends(oauth2_scheme), profile_service: ProfileService = Depends(get_profile_service)):
    return profile_service.update_achievement(achievement_id, achievement, token)

@router.delete("/achievements/{achievement_id}")
def delete_achievement(achievement_id: int, token: str = Depends(oauth2_scheme), profile_service: ProfileService = Depends(get_profile_service)):
    return profile_service.delete_achievement(achievement_id, token)