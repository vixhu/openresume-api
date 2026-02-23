import hashlib

from fastapi import Depends
from passlib.context import CryptContext
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.user_service import UserService, get_user_service
bcrypt_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

class PasswordService:
    def __init__(self,db,
            user_service: UserService):
        self.db = db
        self.user_service = user_service
        

    def _pre_hash(self, password: str) -> str:
        return hashlib.sha256(password.encode()).hexdigest()

    def hash_password(self, plain_password: str) -> str:
        return bcrypt_context.hash(self._pre_hash(plain_password))

    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        return bcrypt_context.verify(self._pre_hash(plain_password), hashed_password)
    
    # def change_password(self, current_password, new_password, token):
    #     user = self.user_service.get



def get_password_service(
        db: Session = Depends(get_db),
        user_service: UserService = Depends(get_user_service)) -> PasswordService:
    return PasswordService(db, user_service)