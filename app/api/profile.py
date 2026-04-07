from fastapi import APIRouter, Depends
from app.services.token_service import oauth2_scheme
from app.services.profile_service import ProfileService, get_profile_service

router = APIRouter(prefix="/profiles", tags=["Profiles API"])

@router.get("/")
def view_resume(token: str = Depends(oauth2_scheme), profile_service: ProfileService = Depends(get_profile_service)):
    return profile_service.view_resume(token)













