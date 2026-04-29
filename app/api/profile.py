from fastapi import APIRouter, Depends
from app.schemas.profiles import ProfileCreate, ProfileUpdate
from app.services.token_service import oauth2_scheme
from app.services.profile_service import ProfileService, get_profile_service

router = APIRouter(prefix="/profiles", tags=["Profiles API"])

@router.get("/")
def view_resume(token: str = Depends(oauth2_scheme), profile_service: ProfileService = Depends(get_profile_service)):
    return profile_service.view_resume(token)

@router.get("/my-resumes")
def view_my_resumes(token: str = Depends(oauth2_scheme), profile_service: ProfileService = Depends(get_profile_service)):
    return profile_service.view_my_resumes(token)
    #test


@router.post("/")
def add_profile(profile: ProfileCreate, token: str = Depends(oauth2_scheme), profile_service: ProfileService = Depends(get_profile_service)):
    return profile_service.add_profile(profile, token)

@router.put("/{profile_id}")
def update_profile(profile_id, profile: ProfileUpdate, token: str = Depends(oauth2_scheme), profile_service: ProfileService = Depends(get_profile_service)):
    return profile_service.update_profile(profile_id, profile, token)

@router.post("/toggle-visibility")
def toggle_visibility(token: str = Depends(oauth2_scheme), profile_service: ProfileService = Depends(get_profile_service)):
    return profile_service.toggle_visibility(token)


# @router.delete("/{profile_id}")
# def delete_profile(profile_id: int, token: str = Depends(oauth2_scheme), profile_service: ProfileService = Depends(get_profile_service)):
#     return profile_service.delete_profile(profile_id, token)

@router.get("/check-username-availability")
def check_username_availability(username, profile_service: ProfileService = Depends(get_profile_service)):
    return profile_service.check_username_availability(username)

@router.get("/public/{username}")
def get_public_resume(username: str, profile_service: ProfileService = Depends(get_profile_service)):
    return profile_service.get_public_resume(username)

@router.get("/university")
def get_university(search:str, profile_service: ProfileService = Depends(get_profile_service)):
    return profile_service.get_university(search)

@router.get("/degree-levels")
def get_degree_levels(profile_service: ProfileService = Depends(get_profile_service)):
    return profile_service.get_degree_levels()

@router.get("/stream")
def get_stream(degree_level, profile_service: ProfileService = Depends(get_profile_service)):
    return profile_service.get_stream(degree_level)









