from fastapi import Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.roles import Role
from app.models.user_roles import UserRole
from app.models.users import User
from app.schemas.roles import RoleCreate
from app.schemas.user_roles import UserRoleCreate
from app.services.user_service import UserService, get_user_service
from app.services.validation_service import ValidationService, get_validation_service


class UserRoleService:
    def __init__(self, db: Session, user_service: UserService, validation_service: ValidationService):
        self.db = db
        self.user_service = user_service
        self.validation_service = validation_service

    def get_role_by_id(self, role_id: int):
        # user = self.user_service.get_user_from_token(token)
        # if not user:
        #     raise HTTPException(status_code=404, detail="User not found")
        
        role = self.db.query(Role).filter(Role.id == role_id).first()
        if not role:
            raise HTTPException(status_code=404, detail="Role not found")
        return role
    
    def create_user_role(self, role_create: UserRoleCreate, token):
        user = self.user_service.get_user_from_token(token)
        role_name = self.db.query(Role.role_name).filter(Role.id == role_create.roleid).first()
        self.validation_service.check_if_role_exists(role_name)
        user_name = self.db.query(User.username).filter(User.id == role_create.userid)
        self.validation_service.check_if_username_exists(user_name)
        
        new_user_role = UserRole(
            user_id = role_create.roleid,
            role_id = role_create.roleid,
            created_by = user.id
        )
        self.db.add(new_user_role)
        self.db.commit()
        return {
            "message": "User Role created successfully"
        }
        

def get_user_role_service(
    db: Session = Depends(get_db),
    user_service: UserService = Depends(get_user_service),
    validaiton_service: ValidationService = Depends(get_validation_service)) -> UserRoleService:
    return UserRoleService(db, user_service, validaiton_service)