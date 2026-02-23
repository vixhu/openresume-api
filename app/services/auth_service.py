from fastapi import Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.users import UserCreate
from app.services.password_service import PasswordService, get_password_service
from app.services.user_service import UserService, get_user_service
from app.services.validation_service import ValidationService, get_validation_service


class AuthService:
    def __init__(self, db,
                 user_service: UserService,
                 validation_service: ValidationService,
                 password_service: PasswordService):
        
        self.db = db
        self.user_service = user_service
        self.validation_serivce = validation_service
        self.password_service = password_service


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
        
        

        # role = self.role_service.get_user_role()
        # temp_token = self.token_service.create_temp_token(new_user.id, role)

        return{
            "message": "User created successfully",
            "username": new_user.username,
            "firstname": new_user.firstname,
            "lastname": new_user.lastname,
            "email": new_user.email,
            # 'temptoken': temp_token

        }









def get_auth_service(
        db: Session = Depends(get_db),
        user_service: UserService = Depends(get_user_service),
        validation_service: ValidationService = Depends(get_validation_service),
        password_service: PasswordService = Depends(get_password_service)) -> AuthService:
    return AuthService(db, user_service, validation_service, password_service)
        

