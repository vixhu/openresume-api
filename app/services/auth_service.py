import datetime
from datetime import timedelta
from fastapi import Depends, HTTPException
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from app.config import Settings
from app.database import get_db
from app.models.educations import Education
from app.models.experiences import Experience
from app.models.password_reset_tokens import PasswordResetToken
from app.models.summaries import Summary
from app.schemas.otp_codes import OTPCreate
from app.schemas.password_reset_tokens import PasswordResetTokenCreate
from app.schemas.users import UserCreate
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
                 otp_service: OTPService):
        
        self.db = db
        self.user_service = user_service
        self.validation_serivce = validation_service
        self.password_service = password_service
        self.token_service = token_service
        self.otp_service = otp_service

    async def register_user(self, user_create: UserCreate):

        if not self.validation_serivce.check_username_validity(user_create.username):
            raise HTTPException(status_code=400, detail="Please try another username")
        self.user_service.check_if_username_exists(user_create.username)

        if not self.validation_serivce.check_firstname_validity(user_create.firstname):
            raise HTTPException(status_code=400, detail="Please try another firstname")
        
        if not self.validation_serivce.check_lastname_validity(user_create.lastname):
            raise HTTPException(status_code=400, detail="Please try another lastname")
        
        self.validation_serivce.validate_summary(summary=user_create.resume.summary)
        
        self.validation_serivce.validate_education(degreeName=user_create.resume.degreeName,
                                                   stream=user_create.resume.stream,
                                                   university=user_create.resume.university,
                                                   fromDate=user_create.resume.educationFromDate,
                                                   toDate=user_create.resume.educationToDate,
                                                   cgpa=user_create.resume.cgpa)
        
        self.validation_serivce.validate_experience(company=user_create.resume.company,
                                                    jobRole=user_create.resume.jobRole,
                                                    description=user_create.resume.experienceDescription,
                                                    fromDate=user_create.resume.experienceFromDate,
                                                    toDate=user_create.resume.experienceToDate,
                                                    location=user_create.resume.location)

        self.validation_serivce.validate_project(projectName=user_create.resume.projectName,
                                                 projectURL=user_create.resume.projectURL,
                                                 description=user_create.resume.projectDescription,
                                                 fromDate=user_create.resume.projectFromDate,
                                                 toDate=user_create.resume.projectToDate)
        
        self.validation_serivce.validate_skill(skillName=user_create.resume.skill)

        self.validation_serivce.validate_achievement(achivementName=user_create.resume.achievementName,
                                                     achivementDate=user_create.resume.achievementDate)

        self.validation_serivce.validate_certification(courseName=user_create.resume.courseName,
                                                       issuedBy=user_create.resume.issuedBy,
                                                       certificateURL=user_create.resume.certificateURL)
        
        self.validation_serivce.validate_profile(mobile=user_create.resume.mobile,
                                                 githubURL=user_create.resume.githubURL,
                                                 linkedinURL=user_create.resume.linkedinURL,
                                                 twitterURL=user_create.resume.twitterURL,
                                                 behanceURL=user_create.resume.behanceURL)

        self.validation_serivce.check_email_validity(user_create.email)
        self.user_service.check_if_email_exists(user_create.email)
        self.validation_serivce.check_password_validity(user_create.password)

        user_create.password = self.password_service.hash_password(user_create.password)
        new_user = self.user_service.create_user(user_create)

        summary = Summary(
            user_id = new_user.id,
            summary = user_create.resume.summary
        )

        education = Education(
            user_id=new_user.id,
            degree_name=user_create.resume.educations.get("degreeName"),
            stream=user_create.resume.educations.get("stream"),
            university=user_create.resume.educations.get("university"),
            from_date=user_create.resume.educations.get("fromDate"),
            to_date=user_create.resume.educations.get("toDate"),
            cgpa=user_create.resume.educations.get("cgpa"),
            is_active= 1,
            created_at=datetime.utcnow(),
            created_by=new_user.id
        )

        experience = Experience(
            
        )




        await self.otp_service.process_otp(OTP_TYPE_EMAIL, new_user)
        role_name = self.user_service.get_user_role(new_user)
        temp_token = self.token_service.create_temp_token(new_user.id, role_name)

        return{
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

        if not self.password_service.verify_password(password, user.password):
            raise HTTPException(status_code=401, detail="Invalid email or password")

        role = self.user_service.get_user_role(user)

        access_token = self.token_service.create_access_token(user.id, role)
        refresh_token = self.token_service.create_refresh_token(user.id, role)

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

        response = JSONResponse(content=result)
        response.set_cookie(
            key="refresh_token",
            value=refresh_token,
            httponly=True,
            secure=True,     
            samesite="Strict"
        )

        return response
    
    def check_password_policy(self, password: str):
        validation_result = self.password_service.check_password_policy(password)
        if not validation_result["is_valid"]:
            return JSONResponse(content={
                "valid": False,
                "message": "Password does not meet the security requirements.",
                "errors": validation_result["errors"]
            })
        else:
            return JSONResponse(content={
                "valid": True,
                "message": "Password meets the security requirements."
            })

    def verify_otp_email(self, token, otpCode):
        user = self.user_service.get_user_from_token(token)
        self.otp_service.check_otp_validity(otpCode)

        return self.otp_service.verify_otp(OTP_TYPE_EMAIL, user, otpCode)
    
    def forgot_password(self, email):
        user = self.user_service.get_user_by_email(email)
        if user is None:
            raise HTTPException(status_code=404, detail="Email not found")
        
        self.otp_service.process_otp(OTP_TYPE_EMAIL, user)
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
            expires_at=expires_at
        )
        self.db.add(new_token)
        self.db.commit()

        return {"message": "OTP is verified", "resetToken": reset_token}

    def reset_password(self, password: PasswordResetTokenCreate):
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

        validation_result = self.password_service.check_password_policy(password.newPassword)
        if not validation_result['is_valid']:
            raise HTTPException(status_code=400, detail=validation_result["errors"])

        user.password_hash = self.password_service.hash_paasword(password.newPassword)
        self.token_service.invalidate_unused_reset_tokens(user.id)
        self.db.commit()

        return {"message": "Password reset successfully"}

    def resend_email_otp(self, email_otp: OTPCreate):
        user = self.user_service.get_user_from_token(email_otp.token)
        if user.is_email_verified:
            return {"message": "Email is already verified"}
        else:
            self.otp_service.process_otp(OTP_TYPE_EMAIL, user)
            self.otp_service.invalidate_unused_otp(OTP_TYPE_EMAIL, user.id)
            return {"message": "OTP sent to your Email"}

def get_auth_service(
        db: Session = Depends(get_db),
        user_service: UserService = Depends(get_user_service),
        validation_service: ValidationService = Depends(get_validation_service),
        password_service: PasswordService = Depends(get_password_service),
        token_service: TokenService = Depends(get_token_service),
        otp_service: OTPService = Depends(get_otp_service)) -> AuthService:
    return AuthService(db, user_service, validation_service, password_service, token_service, otp_service)
        

