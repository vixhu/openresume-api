from typing import Optional
from fastapi import Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.profiles import Profile
from app.models.users import User
from app.schemas.users import UserCreate

class UserService:
    def __init__(self,db):
        self.db = db

    def get_user_by_mobile(self, mobile: int):
        user = self.db.query(Profile).filter(Profile.mobile == mobile).first()
        return user
    
    def get_user_by_email(self, email: str):
        user = self.db.query(User).filter(User.email == email).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        return user
    
    def get_user_by_id(self, id: int):
        user = self.db.query(User).filter(User.id == id).first()
        return user
    
    def check_if_username_exists(self, username: str):
        username = self.db.query(User).filter(User.username == username).first()
        if username:
            raise HTTPException(status_code=400, detail="Username already exists")
        
    def check_if_email_exists(self, email: str):
        email = self.db.query(User).filter(User.email == email).first()
        if email:
            raise HTTPException(status_code=400, detail="Email already exists")
        
    def create_user(self, user_create: UserCreate):
        new_user = User(
            username = user_create.username,
            firstname = user_create.resume.firstname,
            lastname = user_create.resume.lastname,
            email = user_create.email,
            password = user_create.password
            
        )
        self.db.add(new_user)
        self.db.commit()
        return new_user


    def get_user_from_token(self, token) -> Optional[User]:
        user_id = self.token_service.verify_access_token(token)
        user = self.get_user_by_id(user_id)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        return user

    def get_user_role(self,user):
        if user.is_admin == True:
            return "admin"
        return "user"

def get_user_service(
        db: Session = Depends(get_db)) -> UserService:
    return UserService(db)