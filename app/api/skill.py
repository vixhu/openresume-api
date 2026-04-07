from fastapi import APIRouter, Depends
from app.schemas.skills import SkillCreate
from app.services.token_service import oauth2_scheme
from app.services.profile_service import ProfileService, get_profile_service

router = APIRouter(prefix="/skills", tags=["Skills API"])


@router.post("/")
def add_skill(skill: SkillCreate, token: str = Depends(oauth2_scheme), profile_service: ProfileService = Depends(get_profile_service)):
    return profile_service.add_skill(skill, token)

@router.delete("/{skill_id}")
def delete_skill(skill_id: int, token: str = Depends(oauth2_scheme), profile_service: ProfileService = Depends(get_profile_service)):
    return profile_service.delete_skill(skill_id, token)