from fastapi import APIRouter, Depends
from app.services import profile_service
from app.services.token_service import oauth2_scheme
from app.services.profile_service import ProfileService, get_profile_service

router = APIRouter(prefix="/profile", tags=["Profile API"])

@router.post("/")
def view_resume(token: str = Depends(oauth2_scheme), profile_service: ProfileService = Depends(get_profile_service)):
    return profile_service.view_resume(token)

@router.post("/add-summary")
def add_summary(token: str = Depends(oauth2_scheme), profile_service: ProfileService = Depends(get_profile_service)):
    return profile_service.add_summary(token)

@router.post("/update-summary")
def add_summary(token: str = Depends(oauth2_scheme), profile_service: ProfileService = Depends(get_profile_service)):
    return profile_service.update_summary(token)

