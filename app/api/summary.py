from fastapi import APIRouter, Depends
from app.services.token_service import oauth2_scheme
from app.services.profile_service import ProfileService, get_profile_service

router = APIRouter(prefix="/summaries", tags=["Summaries API"])


@router.post("/")
def add_summary(summary, token: str = Depends(oauth2_scheme), profile_service: ProfileService = Depends(get_profile_service)):
    return profile_service.add_summary(summary, token)

@router.put("/{summary_id}")
def update_summary(summary_id, summary, token: str = Depends(oauth2_scheme), profile_service: ProfileService = Depends(get_profile_service)):
    return profile_service.update_summary(summary_id, summary, token)
