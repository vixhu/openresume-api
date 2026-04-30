import datetime
from datetime import timedelta, datetime
import token
from fastapi import Depends, HTTPException
from fastapi.responses import JSONResponse
import jwt
from sqlalchemy import func
from sqlalchemy.orm import Session
from app.config import Settings
from app.database import get_db
from app.models.achievements import Achievement
from app.models.certifications import Certification
from app.models.educations import Education
from app.models.experiences import Experience
from app.models.password_reset_tokens import PasswordResetToken
from app.models.profiles import Profile
from app.models.projects import Project
from app.models.skills import Skill
from app.models.summaries import Summary
from app.schemas.otp_codes import OTPCreate
from app.schemas.password_reset_tokens import PasswordResetTokenCreate, ResetPasswordRequest
from app.schemas.users import UserCreate
from app.services.communication_service import CommunicationService, get_communication_service
from app.services.otp_service import OTPService, get_otp_service
from app.services.password_service import PasswordService, get_password_service
from app.services.token_service import TokenService, get_token_service
from app.services.user_service import UserService, get_user_service
from app.services.validation_service import ValidationService, get_validation_service
settings = Settings()

OTP_TYPE_EMAIL = "Email"

class AuthService:
    def __init__(self, db,
                 user_service: UserService,
                 validation_service: ValidationService,
                 password_service: PasswordService,
                 token_service: TokenService,
                 otp_service: OTPService,
                 communication_service: CommunicationService):
        
        self.db = db
        self.user_service = user_service
        self.validation_serivce = validation_service
        self.password_service = password_service
        self.token_service = token_service
        self.otp_service = otp_service
        self.communication_service = communication_service

    async def register_user(self, user_create: UserCreate):
        if not self.validation_serivce.check_username_validity(user_create.username):
            raise HTTPException(status_code=400, detail="Please try another username")
        self.user_service.check_if_username_exists(user_create.username)

        self.validation_serivce.check_email_validity(user_create.email)
        self.user_service.check_if_email_exists(user_create.email)
        self.validation_serivce.check_password_validity(user_create.password)

        user_create.password = self.password_service.hash_password(user_create.password)
        new_user = self.user_service.create_user(user_create)

        # Validate mandatory resume fields
        if not self.validation_serivce.check_firstname_validity(user_create.resume.firstname):
            raise HTTPException(status_code=400, detail="Please try another firstname")
        
        if not self.validation_serivce.check_lastname_validity(user_create.resume.lastname):
            raise HTTPException(status_code=400, detail="Please try another lastname")
        
        self.validation_serivce.validate_summary(summary=user_create.resume.summary)

        # Validate optional fields only if provided
        if user_create.resume.educations:
            for edu in user_create.resume.educations:
                # Skip items with empty required fields
                if edu.degreeLevel and edu.stream and edu.university and edu.fromDate:
                    self.validation_serivce.validate_education(userId=new_user.id,
                                                               degreeLevel=edu.degreeLevel,
                                                               stream=edu.stream,
                                                               university=edu.university,
                                                               fromDate=edu.fromDate,
                                                               toDate=edu.toDate,
                                                               cgpa=edu.cgpa)
        
        if user_create.resume.experiences:
            for exp in user_create.resume.experiences:
                # Skip items with empty required fields
                if exp.company and exp.jobRole and exp.description and exp.fromDate:
                    self.validation_serivce.validate_experience(userId=new_user.id, 
                                                                company=exp.company,
                                                                jobRole=exp.jobRole,
                                                                description=exp.description,
                                                                fromDate=exp.fromDate,
                                                                toDate=exp.toDate,
                                                                location=exp.location)

        if user_create.resume.projects:
            for proj in user_create.resume.projects:
                # Skip items with empty required fields
                if proj.projectName and proj.description and proj.fromDate:
                    self.validation_serivce.validate_project(userId=new_user.id, 
                                                             projectName=proj.projectName,
                                                             projectURL=proj.projectURL,
                                                             description=proj.description,
                                                             fromDate=proj.fromDate,
                                                             toDate=proj.toDate)
            
        if user_create.resume.skills:
            for skill in user_create.resume.skills:
                # Skip items with empty required fields
                if skill.skillName:
                    self.validation_serivce.validate_skill(userId=new_user.id, skillName=skill.skillName)

        if user_create.resume.achievements:
            for achievement in user_create.resume.achievements:
                # Skip items with empty required fields
                if achievement.achievementName and achievement.date:
                    self.validation_serivce.validate_achievement(userId=new_user.id, 
                                                                 achievementName=achievement.achievementName,
                                                                 date=achievement.date)

        if user_create.resume.certifications:
            for certificate in user_create.resume.certifications:
                # Skip items with empty required fields
                if certificate.courseName and certificate.issuedBy:
                    self.validation_serivce.validate_certification(userId=new_user.id, 
                                                                   courseName=certificate.courseName,
                                                                   issuedBy=certificate.issuedBy,
                                                                   certificateURL=certificate.certificateURL)
        
        if user_create.resume.profiles:
            # Skip validation if profiles has no required data
            if user_create.resume.profiles.mobile or user_create.resume.profiles.githubURL or user_create.resume.profiles.linkedinURL or user_create.resume.profiles.twitterURL or user_create.resume.profiles.behanceURL:
                self.validation_serivce.validate_profile(mobile=user_create.resume.profiles.mobile,
                                                         githubURL=user_create.resume.profiles.githubURL,
                                                         linkedinURL=user_create.resume.profiles.linkedinURL,
                                                         twitterURL=user_create.resume.profiles.twitterURL,
                                                         behanceURL=user_create.resume.profiles.behanceURL)

        # Create mandatory summary
        summary = Summary(
            user_id=new_user.id,
            summary=user_create.resume.summary,
            created_by=new_user.id
        )

        # Create optional records only if provided
        educations = []
        if user_create.resume.educations:
            for edu in user_create.resume.educations:
                # Skip items with empty required fields
                if edu.degreeLevel and edu.stream and edu.university and edu.fromDate:
                    education = Education(
                        user_id=new_user.id,
                        degree_level=edu.degreeLevel,
                        stream=edu.stream,
                        university=edu.university,
                        from_date=edu.fromDate,
                        to_date=edu.toDate,
                        cgpa=edu.cgpa,
                        is_active=1,
                        created_at=datetime.utcnow(),
                        created_by=new_user.id
                    )
                    educations.append(education)

        experiences = []
        if user_create.resume.experiences:
            for exp in user_create.resume.experiences:
                # Skip items with empty required fields
                if exp.company and exp.jobRole and exp.description and exp.fromDate:
                    experience = Experience(
                        user_id=new_user.id,
                        job_role=exp.jobRole,
                        company=exp.company,
                        description=exp.description,
                        from_date=exp.fromDate,
                        to_date=exp.toDate,
                        location=exp.location,
                        is_active=1,
                        created_at=datetime.utcnow(),
                        created_by=new_user.id
                    )
                    experiences.append(experience)

        projects = []
        if user_create.resume.projects:
            for proj in user_create.resume.projects:
                # Skip items with empty required fields
                if proj.projectName and proj.description and proj.fromDate:
                    project = Project(
                        user_id=new_user.id,
                        project_name=proj.projectName,
                        project_url=proj.projectURL,
                        description=proj.description,
                        from_date=proj.fromDate,
                        to_date=proj.toDate,
                        is_active=1,
                        created_at=datetime.utcnow(),
                        created_by=new_user.id
                    )
                    projects.append(project)

        skills = []
        if user_create.resume.skills:
            for skill_item in user_create.resume.skills:
                # Skip items with empty required fields
                if skill_item.skillName:
                    skill = Skill(
                        user_id=new_user.id,
                        skill_name=skill_item.skillName,
                        created_at=datetime.utcnow(),
                        created_by=new_user.id
                    )
                    skills.append(skill)
        
        achievements = []
        if user_create.resume.achievements:
            for ach in user_create.resume.achievements:
                # Skip items with empty required fields
                if ach.achievementName and ach.date:
                    achievement = Achievement(
                        user_id=new_user.id,
                        achievement_name=ach.achievementName,
                        date=ach.date,
                        is_active=1,
                        created_at=datetime.utcnow(),
                        created_by=new_user.id
                    )
                    achievements.append(achievement)

        certifications = []
        if user_create.resume.certifications:
            for cert in user_create.resume.certifications:
                # Skip items with empty required fields
                if cert.courseName and cert.issuedBy:
                    certification = Certification(
                        user_id=new_user.id,
                        course_name=cert.courseName,
                        issued_by=cert.issuedBy,
                        certificate_url=cert.certificateURL,
                        is_active=1,
                        created_at=datetime.utcnow(),
                        created_by=new_user.id
                    )
                    certifications.append(certification)

        # Create profile only if provided
        profile = None
        if user_create.resume.profiles:
            # Skip profile creation if all fields are empty
            if (user_create.resume.profiles.mobile or user_create.resume.profiles.githubURL or 
                user_create.resume.profiles.linkedinURL or user_create.resume.profiles.twitterURL or 
                user_create.resume.profiles.behanceURL):
                profile = Profile(
                    user_id=new_user.id,
                    mobile=user_create.resume.profiles.mobile,
                    github_url=user_create.resume.profiles.githubURL,
                    linkedin_url=user_create.resume.profiles.linkedinURL,
                    twitter_url=user_create.resume.profiles.twitterURL,
                    behance_url=user_create.resume.profiles.behanceURL,
                    created_at=datetime.utcnow(),
                    created_by=new_user.id
                )

        try:
            self.db.add(summary)
            if educations:
                self.db.add_all(educations)
            if experiences:
                self.db.add_all(experiences)
            if projects:
                self.db.add_all(projects)
            if skills:
                self.db.add_all(skills)
            if achievements:
                self.db.add_all(achievements)
            if certifications:
                self.db.add_all(certifications)
            if profile:
                self.db.add(profile)

            self.db.commit()

        except Exception as e:
            self.db.rollback()
            raise HTTPException(status_code=500, detail=str(e))

        token = self.token_service.create_email_verification_token(email=new_user.email)
        await self.communication_service.send_verification_email(new_user.email, new_user.firstname, token)
        role_name = self.user_service.get_user_role(new_user)
        temp_token = self.token_service.create_temp_token(new_user.id, role_name)

        return {
            "message": "User created successfully",
            "username": new_user.username,
            "firstname": new_user.firstname,
            "lastname": new_user.lastname,
            "email": new_user.email,
            "temptoken": temp_token
        }

    def login(self, email: str, password: str):
        user = self.user_service.get_user_by_email(email)
        if not user:
            raise HTTPException(status_code=401, detail="Invalid email or password")

        if not user.password:
            raise HTTPException(status_code=401, detail="Invalid email or password")
        
        if not user.is_active:
            raise HTTPException(status_code=401, detail="Invalid email or password")
        
        if not user.is_email_verified:
            raise HTTPException(status_code=401, detail="Invalid email or password")

        if not self.password_service.verify_password(password, user.password):
            raise HTTPException(status_code=401, detail="Invalid email or password")

        role = self.user_service.get_user_role(user)

        access_token = self.token_service.create_access_token(user.id, role)
        # refresh_token = self.token_service.create_refresh_token(user.id, role)

        result = {
            "accessToken": access_token,
            "tokenType": "bearer",
            "expiresIn": settings.access_token_expire_minutes * 60,
            "user": {
                "id": user.id,
                "firstName": user.firstname,
                "lastName": user.lastname,
                "email": user.email,
                "isEmailVerified": bool(user.is_email_verified),
                "isPageActive": bool(user.is_page_active),
                "isActive": bool(user.is_active),
                "isAdmin": bool(user.is_admin),
            }
        }
        return result

        # response = JSONResponse(content=result)
        # response.set_cookie(
        #     key="refresh_token",
        #     value=refresh_token,
        #     httponly=True,
        #     secure=True,     
        #     samesite="Strict"
        # )

        # return response
    
    def check_password_policy(self, password: str):
        return self.validation_serivce.check_password_validity(password)
    
    def verify_email(self, token: str):
        try:
            payload = jwt.decode(token, settings.email_secret, algorithms=[settings.algorithm])
            email = payload.get("sub")

            if not email:
                raise HTTPException(status_code=400, detail="Invalid token")

            user = self.user_service.get_user_by_email(email)
            if not user:
                raise HTTPException(status_code=404, detail="User not found")

            user.is_email_verified = True
            self.db.commit()

            return {
                "message": "Email verified successfully"
            }

        except Exception:
            raise HTTPException(status_code=400, detail="Invalid or expired token")

    def verify_otp_email(self, token, otpCode):
        user = self.user_service.get_user_from_token(token)
        self.otp_service.check_otp_validity(otpCode)

        result = self.otp_service.verify_otp(OTP_TYPE_EMAIL, user, otpCode)
        
        return {
            "message": "Email verified successfully",
            "nextAction": "Please go to login"
        }
    
    async def forgot_password(self, email):
        user = self.user_service.get_user_by_email(email)
        if user is None:
            raise HTTPException(status_code=404, detail="Email not found")
        
        subject = "OpenResume - Reset Your Password"
        await self.otp_service.process_otp(OTP_TYPE_EMAIL, user, subject)
        role = self.user_service.get_user_role(user)
        temp_token = self.token_service.create_temp_token(user.id, role)

        return {"message": "OTP has been sent to your email", "token": temp_token}

    def verify_password_otp(self, token: str, otp: str):
        user = self.user_service.get_user_from_token(token)
        self.otp_service.check_otp_validity(otp)
        self.otp_service.verify_otp(OTP_TYPE_EMAIL, user, otp)
        role = self.user_service.get_user_role(user)
        reset_token = self.token_service.create_reset_token(user.id, role)
        expires_at = datetime.now() + timedelta(minutes=settings.reset_token_expire_minutes)

        new_token = PasswordResetToken(
            user_id=user.id,  
            reset_token=reset_token,
            expires_at=expires_at,
            created_by =user.id
        )
        self.db.add(new_token)
        self.db.commit()

        return {"message": "OTP is verified", "resetToken": reset_token}

    def reset_password(self, password: ResetPasswordRequest):
        user = self.user_service.get_user_from_token(password.resetToken)

        db_token = self.db.query(PasswordResetToken).filter(
            PasswordResetToken.user_id == user.id,
            PasswordResetToken.reset_token == password.resetToken,
            PasswordResetToken.is_used == False,
            PasswordResetToken.expires_at > datetime.now()
        ).first()
        if db_token is None:
            raise HTTPException(status_code=401, detail="Invalid or expired reset token")
        db_token.is_used = True
        db_token.updated_at = datetime.now()

        validation_result = self.validation_serivce.check_password_validity(password.newPassword)
        if not validation_result["is_valid"]:
            return JSONResponse(content={
                "valid": False,
                "message": "Password does not meet the security requirements.",
                "errors": validation_result["errors"]
            })

        user.password = self.password_service.hash_password(password.newPassword)
        self.token_service.invalidate_unused_reset_tokens(user.id)
        self.db.commit()

        return {"message": "Password reset successfully"}

    async def resend_otp(self, otp: OTPCreate, subject):
        user = self.user_service.get_user_from_token(otp.token)
        if user.is_email_verified:
            return {"message": "Email is already verified"}
        else:
            await self.otp_service.process_otp(OTP_TYPE_EMAIL, user, subject=subject)
            self.otp_service.invalidate_unused_otp(OTP_TYPE_EMAIL, user.id)
            return {"message": "OTP sent to your Email"}

def get_auth_service(
        db: Session = Depends(get_db),
        user_service: UserService = Depends(get_user_service),
        validation_service: ValidationService = Depends(get_validation_service),
        password_service: PasswordService = Depends(get_password_service),
        token_service: TokenService = Depends(get_token_service),
        otp_service: OTPService = Depends(get_otp_service),
        communication_service: CommunicationService = Depends(get_communication_service)) -> AuthService:
    return AuthService(db, user_service, validation_service, password_service, token_service, otp_service, communication_service)
        

