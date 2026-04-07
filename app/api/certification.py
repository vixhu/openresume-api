from fastapi import APIRouter, Depends
from app.schemas.certifications import CertificationCreate, CertificationUpdate
from app.services.token_service import oauth2_scheme
from app.services.profile_service import ProfileService, get_profile_service

router = APIRouter(prefix="/certification", tags=["Certifications API"])




@router.post("/certifications")
def add_certification(certification: CertificationCreate, token: str = Depends(oauth2_scheme), profile_service: ProfileService = Depends(get_profile_service)):
    return profile_service.add_certification(certification, token)

@router.put("/certifications/{certification_id}")
def update_certification(certification_id, certification: CertificationUpdate, token: str = Depends(oauth2_scheme), profile_service: ProfileService = Depends(get_profile_service)):
    return profile_service.update_certification(certification_id, certification, token)

@router.delete("/certifications/{certification_id}")
def delete_certification(certification_id: int, token: str = Depends(oauth2_scheme), profile_service: ProfileService = Depends(get_profile_service)):
    return profile_service.delete_certification(certification_id, token)

