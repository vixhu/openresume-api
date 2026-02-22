from app.models.profiles import Profile
from app.models.users import User

class UserService:
    def __init__(self,db):
        self.db = db

    def get_user_by_mobile(self, mobile: int):
        user = self.db.query(Profile).filter(Profile.mobile == mobile).first()
        return user
    
    def get_user_by_email(self, email: str):
        user = self.db.query(User).filter(User.email == email).first()
        return user
    
    def get_user_by_id(self, id: int):
        user = self.db.query(User).filter(User.id == id).first()
        return user

    def get_user_from_token(self, token);
        user = self.t
        
