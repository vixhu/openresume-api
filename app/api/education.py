from fastapi import APIRouter, Depends
from app.schemas.educations import EducationCreate, EducationUpdate
from app.services.token_service import oauth2_scheme
from app.services.profile_service import ProfileService, get_profile_service

router = APIRouter(prefix="/educations", tags=["Educations API"])


@router.post("/")
def add_education(education: EducationCreate, token: str = Depends(oauth2_scheme), profile_service: ProfileService = Depends(get_profile_service)):
    return profile_service.add_education(education, token)

@router.put("/{education_id}")
def update_education(education_id: int, education: EducationUpdate, token: str = Depends(oauth2_scheme), profile_service: ProfileService = Depends(get_profile_service)):
    return profile_service.update_education(education_id, education, token)

@router.delete("/{education_id}")
def delete_education(education_id: int, token: str = Depends(oauth2_scheme), profile_service: ProfileService = Depends(get_profile_service)):
    return profile_service.delete_education(education_id, token)