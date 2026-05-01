from app.services.password_service import get_password_service
from app.services.password_service import PasswordService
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
                 token_service: TokenService,
                 password_service: PasswordService):
        self.db = db
        self.user_service = user_service
        self.validation_service = validation_service
        self.token_service = token_service
        self.password_service = password_service

    def get_settings(self, token: str):
        user = self.user_service.get_user_from_token(token)
        return {
            "username": user.username,
            "email": user.email,
            "firstname": user.firstname,
            "lastname": user.lastname
        }

    def update_username(self, username: str, token):
        user = self.user_service.get_user_from_token(token)
        self.validation_service.check_username_validity(username)
        
        if username != user.username:
            existing_user = self.db.query(User).filter(User.username == username).first()
            if existing_user:
                raise HTTPException(status_code=400, detail="Username already exists")
        
        user.username = username
        self.db.commit()
        return{
            "message": "Username updated successfully"
        }

    def update_password(self, password: str, token):
        user = self.user_service.get_user_from_token(token)
        validation_result = self.validation_service.check_password_validity(password)
        if not validation_result["is_valid"]:
             raise HTTPException(status_code=400, detail=validation_result["errors"][0])
             
        hash_password = self.password_service.hash_password(password)
        user.password = hash_password
        self.db.commit()
        return{
            "message": "Password updated successfully"
        }

    def update_email(self, email: str, token):
        user = self.user_service.get_user_from_token(token)
        self.validation_service.check_email_validity(email)
        
        if email != user.email:
            existing_user = self.db.query(User).filter(User.email == email).first()
            if existing_user:
                raise HTTPException(status_code=400, detail="Email already exists")
                
        user.email = email
        self.db.commit()
        return{
            "message": "Email updated successfully"
        }
    
    def update_firstname(self, firstname: str, token):
        user = self.user_service.get_user_from_token(token)
        self.validation_service.check_firstname_validity(firstname)
        user.firstname = firstname
        self.db.commit()
        return{
            "message": "Firstname updated successfully"
        }
    
    def update_lastname(self, lastname: str, token):
        user = self.user_service.get_user_from_token(token)
        self.validation_service.check_lastname_validity(lastname)
        user.lastname = lastname
        self.db.commit()
        return{
            "message": "Lastname updated successfully"
        }

def get_settings_service(db : Session = Depends(get_db),
                        user_service: UserService = Depends(get_user_service),
                        validation_service: ValidationService = Depends(get_validation_service),
                        token_service: TokenService = Depends(get_token_service),
                        password_service: PasswordService = Depends(get_password_service)) -> SettingsService:
    return SettingsService(db, user_service, validation_service, token_service, password_service)

