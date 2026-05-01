from app.services.settings_service import SettingsService, get_settings_service
from fastapi import APIRouter, Depends, UploadFile, File, Query
from app.services.token_service import oauth2_scheme
from app.schemas.settings import (
    UpdateUsernameRequest, 
    UpdateEmailRequest, 
    UpdatePasswordRequest, 
    UpdateFirstNameRequest, 
    UpdateLastNameRequest,
    SettingsResponse
)

router = APIRouter(prefix="/settings", tags=["Settings API"])


@router.get("", response_model=SettingsResponse)
def get_settings(token: str = Depends(oauth2_scheme), settings_service: SettingsService = Depends(get_settings_service)):
    return settings_service.get_settings(token)

@router.post("/update-username")
def update_username(request: UpdateUsernameRequest, token: str = Depends(oauth2_scheme), settings_service: SettingsService = Depends(get_settings_service)):
    return settings_service.update_username(request.username, token)  

@router.post("/update-password")
def update_password(request: UpdatePasswordRequest, token: str = Depends(oauth2_scheme), settings_service: SettingsService = Depends(get_settings_service)):
    return settings_service.update_password(request.password, token)  

@router.post("/update-email")
def update_email(request: UpdateEmailRequest, token: str = Depends(oauth2_scheme), settings_service: SettingsService = Depends(get_settings_service)):
    return settings_service.update_email(request.email, token)  

@router.post("/update-firstname")
def update_firstname(request: UpdateFirstNameRequest, token: str = Depends(oauth2_scheme), settings_service: SettingsService = Depends(get_settings_service)):
    return settings_service.update_firstname(request.firstname, token)  

@router.post("/update-lastname")
def update_lastname(request: UpdateLastNameRequest, token: str = Depends(oauth2_scheme), settings_service: SettingsService = Depends(get_settings_service)):
    return settings_service.update_lastname(request.lastname, token)  


@router.post("/upload-profile-image")
def upload_profile_image(
    file: UploadFile = File(...),
    token: str = Depends(oauth2_scheme),
    settings_service: SettingsService = Depends(get_settings_service)):
    return settings_service.upload_profile_image(file, token)


@router.post("/set-avatar")
def set_avatar(
    seed: str = Query(...),
    token: str = Depends(oauth2_scheme),
    settings_service: SettingsService = Depends(get_settings_service)):
    return settings_service.set_avatar(seed, token)


@router.get("/profile-image")
def get_profile_image(
    token: str = Depends(oauth2_scheme),
    settings_service: SettingsService = Depends(get_settings_service)):
    return settings_service.get_profile_image(token)


@router.delete("/profile-image")
def delete_profile_image(
    token: str = Depends(oauth2_scheme),
    settings_service: SettingsService = Depends(get_settings_service)):
    return settings_service.delete_profile_image(token)