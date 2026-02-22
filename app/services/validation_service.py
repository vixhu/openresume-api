import re
from email_validator import validate_email, EmailNotValidError
from fastapi import HTTPException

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
    
    

