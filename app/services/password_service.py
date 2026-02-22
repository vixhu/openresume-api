from passlib.context import CryptContext

from app.services.user_service import UserService
bcrypt_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

class PasswordService:
    def __init__(self,db,
            user_service: UserService):
        self.db = db
        self.user_service = user_service
        

    @staticmethod
    def hash_password(plain_password: str) -> str:
        hashed_password = bcrypt_context.hash(plain_password)
        return hashed_password
    
    @staticmethod
    def verify_password(plain_password: str, hashed_password: str) -> bool:
        return bcrypt_context.verify(plain_password, hashed_password)
    
    def change_password(self, current_password, new_password, token):
        user = self.user_service.get