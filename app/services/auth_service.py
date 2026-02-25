from fastapi import Depends, HTTPException
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from app.config import Settings
from app.database import get_db
from app.schemas.users import UserCreate
from app.services.password_service import PasswordService, get_password_service
from app.services.token_service import TokenService, get_token_service
from app.services.user_service import UserService, get_user_service
from app.services.validation_service import ValidationService, get_validation_service
settings = Settings()



class AuthService:
    def __init__(self, db,
                 user_service: UserService,
                 validation_service: ValidationService,
                 password_service: PasswordService,
                 token_service: TokenService):
        
        self.db = db
        self.user_service = user_service
        self.validation_serivce = validation_service
        self.password_service = password_service
        self.token_service = token_service


    def register_user(self, user_create: UserCreate):
        if not self.validation_serivce.check_username_validity(user_create.username):
            raise HTTPException(status_code=400, detail="Please try another username")
        
        self.user_service.check_if_username_exists(user_create.username)
        self.validation_serivce.check_firstname_validity(user_create.firstname)
        self.validation_serivce.check_lastname_validity(user_create.lastname)
        self.validation_serivce.check_email_validity(user_create.email)
        self.user_service.check_if_email_exists(user_create.email)
        self.validation_serivce.check_password_validity(user_create.password)

        user_create.password = self.password_service.hash_password(user_create.password)
        new_user = self.user_service.create_user(user_create)
        role_name = self.user_service.get_user_role(new_user)
        temp_token = self.token_service.create_temp_token(new_user.id, role_name)

        return{
            "message": "User created successfully",
            "username": new_user.username,
            "firstname": new_user.firstname,
            "lastname": new_user.lastname,
            "email": new_user.email,
            'temptoken': temp_token

        }

    def login(self, email: str, password: str):
        user = self.user_service.get_user_by_email(email)
        if not user:
            raise HTTPException(status_code=401, detail="Invalid email or password")

        if not user.password:
            raise HTTPException(status_code=401, detail="Invalid email or password")
        
        if not user.is_active:
            raise HTTPException(status_code=401, detail="Invalid email or password")

        if not self.password_service.verify_password(password, user.password):
            raise HTTPException(status_code=401, detail="Invalid email or password")

        role = self.user_service.get_user_role(user)

        access_token = self.token_service.create_access_token(user.id, role)
        refresh_token = self.token_service.create_refresh_token(user.id, role)

        result = {
            "accessToken": access_token,
            "tokenType": "bearer",
            "expiresIn": settings.access_token_expire_minutes * 60,
            "user": {
                "id": user.id,
                "firstName": user.firstname,
                "lastName": user.lastname,
                "email": user.email,
                "isEmailVerified": bool(user.is_email_verified),
                "isPageActive": bool(user.is_page_active),
                "isActive": bool(user.is_active),
                "isAdmin": bool(user.is_admin),
            }
        }

        response = JSONResponse(content=result)
        response.set_cookie(
            key="refresh_token",
            value=refresh_token,
            httponly=True,
            secure=True,     
            samesite="Strict"
        )

        return response








def get_auth_service(
        db: Session = Depends(get_db),
        user_service: UserService = Depends(get_user_service),
        validation_service: ValidationService = Depends(get_validation_service),
        password_service: PasswordService = Depends(get_password_service),
        token_service: TokenService = Depends(get_token_service)) -> AuthService:
    return AuthService(db, user_service, validation_service, password_service, token_service)
        

