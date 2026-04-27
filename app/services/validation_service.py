import re
from email_validator import validate_email, EmailNotValidError
from fastapi import Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.achievements import Achievement
from app.models.certifications import Certification
from app.models.degree_levels import DegreeLevel
from app.models.educations import Education
from app.models.experiences import Experience
from app.models.projects import Project
from app.models.skills import Skill
from app.models.streams import Stream
from app.models.universities import University
from app.models.users import User
from app.schemas.password_policy_settings import PasswordPolicySettings
from app.services.user_service import UserService, get_user_service


summaryLimit = 150
mobileNumberLimit = 15
URLLimit = 2000
companyLimit = 100
jobRoleLimit = 100
descriptionLimit = 500
projectNameLimit = 1000
projectDescriptionLimit = 2000
projectURLLimit = 1000
skillNameLimit = 50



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
            return {
                "is_valid": False,
                "errors": ["Password must not contain spaces"]
            }

        if len(password) < policy.minLength:
            errors.append(f"Password must be at least {policy.minLength} characters long")

        if len(password) > policy.maxLength:
            errors.append(f"Password must be less than {policy.maxLength} characters")

        if policy.requireUppercase and not re.search(r'[A-Z]', password):
            errors.append("Password must contain at least one uppercase letter")

        if policy.requireLowercase and not re.search(r'[a-z]', password):
            errors.append("Password must contain at least one lowercase letter")

        if policy.requireNumber and not re.search(r'[0-9]', password):
            errors.append("Password must contain at least one number")

        if policy.requireSpecialChar and not re.search(r'[!@#$%^&*(),.?\":{}|<>]', password):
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
        
    def validate_education(self, userId, degreeLevel, stream, university, fromDate, toDate, cgpa):
        print(degreeLevel)
        
        if not degreeLevel:
            raise HTTPException(status_code=404, detail="Please select a degree")
        if not self.db.query(DegreeLevel).filter(DegreeLevel.id == degreeLevel).all():
            raise HTTPException(status_code=404, detail="Please enter a valid degree")
        
        if not stream:
            raise HTTPException(status_code=404, detail="Please select a stream")
        if not self.db.query(Stream).filter(Stream.id == stream).first():
            raise HTTPException(status_code=404, detail="Please enter a valid stream")
        
        if degreeLevel and not self.db.query(Stream).filter(Stream.degree_level_id == degreeLevel,Stream.id == stream).first():
            raise HTTPException(status_code=404, detail="Please enter a valid degree & stream")
            
        if not university:
            raise HTTPException(status_code=404, detail="Please select a university")
        if not self.db.query(University).filter(University.id == university).first():
            raise HTTPException(status_code=404, detail="Please enter a valid university")
        
        if not fromDate:
            raise HTTPException(status_code=404, detail="Please enter the from date")
        
        if self.db.query(Education).filter(
            Education.user_id == userId,
            Education.degree_level == degreeLevel,
            Education.stream == stream,
            Education.university == university,
            Education.from_date == fromDate,
            Education.to_date == toDate,
            Education.cgpa == cgpa
        ).first():
            raise HTTPException(status_code=400, detail="Education already exists")
            
        
    def validate_experience(self, userId, company, jobRole, description, fromDate, toDate, location):
        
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
        
        if self.db.query(Experience).filter(
            Experience.user_id == userId,
            Experience.company == company,
            Experience.job_role == jobRole,
            Experience.description == description,
            Experience.from_date == fromDate,
            Experience.to_date == toDate,
            Experience.location == location
        ).first():
            raise HTTPException(status_code=400, detail="Experience already exists")
        
    def validate_project(self, userId, projectName, projectURL, description, fromDate, toDate):

        if not projectName:
            raise HTTPException(status_code=404, detail="Please enter a Project")
        if len(projectName) > projectNameLimit:
            raise HTTPException(status_code=400, detail="Project character limit exceeded")
        
        if len(projectURL) > projectURLLimit:
            raise HTTPException(status_code=400, detail="Project URL character limit exceeded")
        
        if not description:
            raise HTTPException(status_code=404, detail="Please enter a descritpion")
        if len(description) > projectDescriptionLimit:
            raise HTTPException(status_code=400, detail="Project Description character limit exceeded")
        
        if not fromDate:
            raise HTTPException(status_code=404, detail="Please enter the from date")
        
        if self.db.query(Project).filter(
            Project.user_id == userId,
            Project.project_name == projectName,
            Project.project_url == projectURL,
            Project.description == description,
            Project.from_date == fromDate,
            Project.to_date == toDate,
        ).first():
            raise HTTPException(status_code=400, detail="Project already exists")
        
    def validate_skill(self, userId, skillName):

        if not skillName:
            raise HTTPException(status_code=404, detail="Please enter a Skill")
        if self.db.query(Skill).filter(Skill.user_id == userId, Skill.skill_name == skillName).first():
            raise HTTPException(status_code=400, detail="Skill already exists")
        
        if len(skillName) > skillNameLimit:
            raise HTTPException(status_code=400, detail="Skill name character limit exceeded")
        
        if self.db.query(Skill).filter(Skill.user_id == userId, 
                                       Skill.skill_name == skillName).first():
            raise HTTPException(status_code=400, detail="Skill already exists")
        
    def validate_achievement(self, userId, achievementName, date):

        if not achievementName:
            raise HTTPException(status_code=404, detail="Please enter the Achievement Name")
        if not date:
            raise HTTPException(status_code=404, detail="Please enter a date")
        
        if self.db.query(Achievement).filter(Achievement.user_id == userId,
                                             Achievement.achievement_name == achievementName, 
                                             Achievement.date == date).first():
            raise HTTPException(status_code=400, detail="Achievement already exists")
        
    def validate_certification(self, userId, courseName, issuedBy, certificateURL):

        if not courseName:
            raise HTTPException(status_code=404, detail="Please enter the Course")
        if not issuedBy:
            raise HTTPException(status_code=404, detail="Please enter the Issuer")
        if not certificateURL:
            raise HTTPException(status_code=404, detail="Please enter a Certificate URL")
        
        if self.db.query(Certification).filter(Certification.user_id == userId,
                                               Certification.course_name == courseName,
                                               Certification.issued_by == issuedBy, 
                                               Certification.certificate_url == certificateURL).first():
            raise HTTPException(status_code=400, detail="Certification already exists")
        
    def validate_profile(self, mobile, githubURL, linkedinURL, twitterURL, behanceURL):
        if mobile:
            if not mobile.isdigit():
                raise HTTPException(status_code=400, detail="Mobile number must contain only digits")
            if len(mobile) > mobileNumberLimit:
                raise HTTPException(status_code=400, detail="Mobile number character limit exceeded")
        if githubURL:
            if len(githubURL) > URLLimit:
                raise HTTPException(status_code=400, detail="GitHub URL character limit exceeded")  
        if linkedinURL:
            if len(linkedinURL) > URLLimit:
                raise HTTPException(status_code=400, detail="LinkedIn URL character limit exceeded")
        if twitterURL:
            if len(twitterURL) > URLLimit:
                raise HTTPException(status_code=400, detail="Twitter URL character limit exceeded") 
        if behanceURL:
            if len(behanceURL) > URLLimit:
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