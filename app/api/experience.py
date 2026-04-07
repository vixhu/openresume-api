from fastapi import APIRouter, Depends
from app.schemas.experiences import ExperienceCreate, ExperienceUpdate
from app.services.token_service import oauth2_scheme
from app.services.profile_service import ProfileService, get_profile_service

router = APIRouter(prefix="/experiences", tags=["Experiences API"])


@router.post("/")
def add_experience(experience: ExperienceCreate, token: str = Depends(oauth2_scheme), profile_service: ProfileService = Depends(get_profile_service)):
    return profile_service.add_experience(experience, token)

@router.put("/{experience_id}")
def update_experience(experience_id, experience: ExperienceUpdate, token: str = Depends(oauth2_scheme), profile_service: ProfileService = Depends(get_profile_service)):
    return profile_service.update_experience(experience_id, experience, token)

@router.delete("/{experience_id}")
def delete_experience(experience_id: int, token: str = Depends(oauth2_scheme), profile_service: ProfileService = Depends(get_profile_service)):
    return profile_service.delete_experience(experience_id, token)