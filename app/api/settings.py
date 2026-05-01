from app.services.settings_service import SettingsService
from app.services.settings_service import get_settings_service
from fastapi import APIRouter, Depends
from app.services.portfolio_service import PortfolioService, get_portfolio_service
from app.services.profile_service import ProfileService, get_profile_service
from app.services.token_service import oauth2_scheme
from app.schemas.portfolio import UpdateTemplateRequest

router = APIRouter(prefix="/settings", tags=["Settings API"])

@router.post("/update-username")
def update_username(username: str, token: str = Depends(oauth2_scheme), settings_service: SettingsService = Depends(get_settings_service)):
    return settings_service.update_username(username, token)  

@router.post("/update-password")
def update_password(password: str, token: str = Depends(oauth2_scheme), settings_service: SettingsService = Depends(get_settings_service)):
    return settings_service.update_password(password, token)  

@router.post("/update-email")
def update_email(email: str, token: str = Depends(oauth2_scheme), settings_service: SettingsService = Depends(get_settings_service)):
    return settings_service.update_email(email, token)  

@router.post("/update-firstname")
def update_firstname(firstname: str, token: str = Depends(oauth2_scheme), settings_service: SettingsService = Depends(get_settings_service)):
    return settings_service.update_firstname(firstname, token)  

@router.post("/update-lastname")
def update_lastname(lastname: str, token: str = Depends(oauth2_scheme), settings_service: SettingsService = Depends(get_settings_service)):
    return settings_service.update_lastname(lastname, token)  





