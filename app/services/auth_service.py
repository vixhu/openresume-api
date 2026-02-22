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
        self.validation_serivce.check_firstname_validity(user_create.firstname)
        self.validation_serivce.check_lastname_validity(user_create.lastname)
        self.validation_serivce.check_email_validity(user_create.email)
        self.validation_serivce.password_service(user_create.password)

        

