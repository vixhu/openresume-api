import re
from email_validator import validate_email, EmailNotValidError
from fastapi import Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.roles import Role
from app.models.users import User
from app.schemas.password_policy_settings import PasswordPolicySettings
from app.schemas.roles import RoleCreate

class ValidationService:
    def __init__(self, db):
        self.db = db

    @staticmethod
    def check_username_validity(username: str) -> bool:
        if not username or len(username) > 16:
            return False
        
        pattern = r'^[A-Za-z][A-Za-z0-9_]*$'
        return bool(re.match(pattern, username))
    
    @staticmethod
    def check_email_validity(email: str):
        try:
            valid = validate_email(email, check_deliverability=True)
            return valid.email  
            
        except EmailNotValidError as e:
            raise HTTPException(status_code=422, detail=str(e))
    
    @staticmethod
    def check_firstname_validity(firstname: str):
        if not firstname or len(firstname) > 50:
            return False
        
        pattern = r'^[A-Za-z][A-Za-z]*$'
        return bool(re.match(pattern, firstname))
    
    @staticmethod
    def check_lastname_validity(lastname: str):
        if not lastname or len(lastname) > 50:
            return False
        
        pattern = r'^[A-Za-z][A-Za-z]*$'
        return bool(re.match(pattern, lastname))
    
    @staticmethod
    def check_password_validity(password: str):
        errors = []
        policy = PasswordPolicySettings()

        if ' ' in password:
            return{
                "is_valid": False,
                "errors": "Password must not contain spaces"
            }
    
        if len(password) < policy.min_length:
            errors.append(f"Password must be at least {policy.min_length} characters long")

        if len(password) > policy.max_length:
            errors.append(f"Password must be less than {policy.max_length} characters")

        if policy.require_uppercase and not re.search(r'^[A-Z]', password):
            errors.append("Password must contain atleast one uppercase letter")

        if policy.require_lowercase and not re.search(r'^[a-z]', password):
            errors.append("Password must contain atleast one lowercase letter")

        if policy.require_number and not re.search(r'^[0-9]', password):
            errors.append("Password requires atleast one number")

        if policy.require_special_char and not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
            errors.append("Password must contain at least one special character")

        return {
            "is_valid": len(errors) == 0,
            "errors": errors
        }
    

    def check_if_role_exists(self, role_name):
        role = self.db.query(Role).filter(Role.role_name == role_name).first()
        if role:
            raise HTTPException(status_code=400, detail="Role already exists")
        
    def check_if_username_exists(self, username):
        username = self.db.query(User).filter(User.username == username).first()
        if username:
            raise HTTPException(status_code=400, detail="Username already exists")


def get_validation_service(
        db: Session = Depends(get_db)) -> ValidationService:
    return ValidationService(db)