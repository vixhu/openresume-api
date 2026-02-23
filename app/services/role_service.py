from fastapi import Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.services.user_service import UserService


def RoleService(self,
        db: Session,
        user_service: UserService):
    self.db = db
    self.user_service = user_service




def get_role_service(
        db: Session = Depends(get_db)) -> RoleService:
    return RoleService(db)
