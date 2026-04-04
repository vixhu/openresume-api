import re
from email_validator import validate_email, EmailNotValidError
from fastapi import Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.users import User
from app.schemas.password_policy_settings import PasswordPolicySettings
from app.services.user_service import UserService, get_user_service


summaryLimit = 150
mobileNumberLimit = 15
URLLimit = 2000
companyLimit = 100
jobRoleLimit = 100
descriptionLimit = 500

class ValidationService:
    def __init__(self, db, 
                 user_service : UserService):
        self.db = db
        self.user_service = user_service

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
        
    def check_if_username_exists(self, username):
        username = self.db.query(User).filter(User.username == username).first()
        if username:
            raise HTTPException(status_code=400, detail="Username already exists")
        
    def validate_summary(self, summary):
        if not summary:
            raise HTTPException(status_code=404, detail="Please enter the summary")
        if len(summary) > summaryLimit:
            raise HTTPException(status_code=400, detail="Character Limit Exceeded")
        
    def validate_education(self, degreeName, stream, university, fromDate):
        if not degreeName:
            raise HTTPException(status_code=404, detail="Please select a degree")
        if not stream:
            raise HTTPException(status_code=404, detail="Please select a stream")
        if not university:
            raise HTTPException(status_code=404, detail="Please select a university")
        if not fromDate:
            raise HTTPException(status_code=404, detail="Please enter the from date")
        
    def validate_experience(self, userId, company, jobRole, description, fromDate):
        self.validate_user_id(userId=userId)
        
        if not company:
            raise HTTPException(status_code=404, detail="Please enter a company")
        if len(company) > companyLimit:
            raise HTTPException(status_code=400, detail="Company character limit exceeded")
        
        if not jobRole:
            raise HTTPException(status_code=404, detail="Please enter a job role")
        if len(company) > jobRoleLimit:
            raise HTTPException(status_code=400, detail="Job Role character limit exceeded")
        
        if not description:
            raise HTTPException(status_code=404, detail="Please enter a descritpion")
        if len(company) > descriptionLimit:
            raise HTTPException(status_code=400, detail="Description character limit exceeded")
        
        if not fromDate:
            raise HTTPException(status_code=404, detail="Please enter the from date")
        
    def validate_project(self, project_name, project_url, description, from_date):
        if not project_name:
            raise HTTPException(status_code=404, detail="Please enter a company")
        if not project_url:
            raise HTTPException(status_code=404, detail="Please enter a job role")
        if not description:
            raise HTTPException(status_code=404, detail="Please enter a descritpion")
        if not from_date:
            raise HTTPException(status_code=404, detail="Please enter the from date")
        
    def validate_skill(self, skill_name):
        if not skill_name:
            raise HTTPException(status_code=404, detail="Please enter a Skill")
        
    def validate_achievement(self, achivement_name, date):
        if not achivement_name:
            raise HTTPException(status_code=404, detail="Please enter the Achivement Name")
        if not date:
            raise HTTPException(status_code=404, detail="Please enter a date")
        
    def validate_certification(self, course_name, issued_by, certificate_url):
        if not course_name:
            raise HTTPException(status_code=404, detail="Please enter the Course")
        if not issued_by:
            raise HTTPException(status_code=404, detail="Please enter the Issuer")
        if not certificate_url:
            raise HTTPException(status_code=404, detail="Please enter a Certificate URL")
        
    def validate_profile(self, mobile, github_url, linkedin_url, twitter_url, behance_url):
        if not mobile.isdigit():
            raise HTTPException(status_code=400, detail="Mobile number must contain only digits")

        if len(mobile) > mobileNumberLimit:
            raise HTTPException(status_code=400, detail="Mobile number character limit exceeded")
        
        if len(github_url) > URLLimit:
            raise HTTPException(status_code=400, detail="GitHub URL character limit exceeded")
        
        if len(linkedin_url) > URLLimit:
            raise HTTPException(status_code=400, detail="LinkedIn URL character limit exceeded")
        
        if len(twitter_url) > URLLimit:
            raise HTTPException(status_code=400, detail="Twitter URL character limit exceeded")
        
        if len(behance_url) > URLLimit:
            raise HTTPException(status_code=400, detail="Behance URL character limit exceeded")

    
    def validate_user_id(self, userId):
        if not userId:
            raise HTTPException(status_code=404, detail="Please enter a UserID")
        if userId not in self.db.query(User).id == userId.first():
            raise HTTPException(status_code=404, detail="Please enter a Valid UserID")
            

        

        
    


def get_validation_service(
        db: Session = Depends(get_db),
        user_service = Depends(get_user_service)) -> ValidationService:
    return ValidationService(db, user_service)