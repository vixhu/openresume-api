from app.schemas.users import UserCreate
from app.services.user_service import UserService
from app.services.validation_service import ValidationService


class AuthService:
    def __init__(self, db,
                 user_service: UserService,
                 validation_service: ValidationService):
        
        self.db = db
        self.user_service = user_service
        self.validation_serivce = validation_service


    def register_user(self, user_create: UserCreate):
        self.validation_serivce.check_username_validity(user_create.username)
