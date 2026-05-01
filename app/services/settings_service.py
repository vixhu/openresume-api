from fastapi import HTTPException
from app.models.users import User
from fastapi import Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.services.token_service import TokenService, get_token_service
from app.services.user_service import UserService, get_user_service
from app.services.validation_service import ValidationService, get_validation_service


class SettingsService:
    def __init__(self, db,
                 user_service: UserService,
                 validation_service: ValidationService,
                 token_service: TokenService):
        self.db = db
        self.user_service = user_service
        self.validation_service = validation_service
        self.token_service = token_service

    def update_username(self, username: str, token):
        user = self.user_service.get_user_from_token(token)
        self.validation_service.check_username_validity(username)
        self.validation_service.check_if_username_exists(username)       
        user.username = username
        self.db.commit()
        return{
            "message": "Username updated successfully"
        }
    

def get_settings_service(db : Session = Depends(get_db),
                        user_service: UserService = Depends(get_user_service),
                        validation_service: ValidationService  =Depends(get_validation_service),
                        token_service: TokenService  =Depends(get_token_service)) -> SettingsService:
    return SettingsService(db, user_service, validation_service, token_service)

