import secrets

import jwt
from app.schemas.otp_codes import OTPResponse
from app.services.communication_service import CommunicationService, get_communication_service
from sqlalchemy.orm import Session
from sqlalchemy import and_, desc
from datetime import datetime, timedelta
from fastapi import HTTPException, Depends
from app.database import get_db
from app.models.otp_codes import OTPCode
from app.models.users import User
from app.schemas.users import UserCreate
from app.config import settings
from app.services.user_service import UserService, get_user_service

OTP_EXPIRY_MINUTES = 10
NO_OF_DIGITS = 6
USER_NOT_FOUND_ERROR = "User not found"

OTP_TYPE_EMAIL = "Email"
OTP_LENGTH = 6

class OTPService:

    def __init__(self, db: Session,
                communication_service: CommunicationService,
                user_service: UserService):
        self.db = db
        self.communication_service=communication_service
        self.user_service = user_service

    @staticmethod
    def generate_otp() -> str:
        return str(secrets.randbelow(10 ** NO_OF_DIGITS)).zfill(NO_OF_DIGITS)
    
    def create_email_token(email: str):
        expire = datetime.now() + timedelta(hours=1)
        payload = {"sub": email, "exp": expire}
        return jwt.encode(payload, settings.email_secret, algorithm=settings.algorithm)


    async def process_otp(self, otpType: str, user, subject):
        otp = self.generate_otp()
        expiry_time = datetime.now() + timedelta(minutes=OTP_EXPIRY_MINUTES)
        new_otp = OTPCode(
            user_id=user.id,
            otp_code=otp,
            otp_type=otpType,
            created_at=datetime.utcnow(),
            created_by=1,
            expires_at=expiry_time,
            is_used=False
        )

        self.db.add(new_otp)
        self.db.commit()
        if otpType == OTP_TYPE_EMAIL:
            email = user.email 
            firstname = user.firstname
            await self.communication_service._send_sms_via_email(email,firstname,otp, subject=subject)
            
        return OTPResponse(
            message=f"OTP sent successfully to {otpType}",
            userId=user.id)


    def verify_otp(self, otpType: str, user: UserCreate, otpCode: str):
        self.check_otp_validity(otpCode)
        # Get the actual user from database using username
        db_user = self.user_service.get_user_by_username(user.username)
        if not db_user:
            raise HTTPException(status_code=404, detail="User not found")
        otp_record = self.db.query(OTPCode).filter(
            and_(
                OTPCode.user_id == db_user.id,
                OTPCode.otp_type == otpType,
                OTPCode.otp_code == otpCode,
                OTPCode.is_used == False,
                OTPCode.expires_at > datetime.now()
            )
        ).first()
        if not otp_record:
            raise HTTPException(status_code=400, detail="Invalid or expired OTP")
        otp_record.is_used = True
        otp_record.updated_at = datetime.now()

        if otpType == OTP_TYPE_EMAIL:
            db_user.is_email_verified = True
            
        self.invalidate_unused_otp(otpType, db_user.id)
        self.db.commit()
        return OTPResponse(
            message=f"{otpType} verified successfully",
            userId=db_user.id
        )


    def invalidate_unused_otp(self, otpType: str, userId: int):
        last_otp_code = self.db.query(OTPCode).filter(OTPCode.user_id == userId).order_by(desc(OTPCode.id)).first()

        query = self.db.query(OTPCode).filter(
            OTPCode.user_id == userId,
            OTPCode.is_used == False,
            OTPCode.otp_type == otpType,
            OTPCode.created_at < datetime.now())

        if last_otp_code:
            query = query.filter(OTPCode.id != last_otp_code.id)

        otp_records = query.all()

        for otp in otp_records:
            otp.is_used = True
            otp.updated_at = datetime.now()

        self.db.commit()


    @staticmethod  
    def check_otp_validity(otp):
        if len(otp) != OTP_LENGTH:
            raise HTTPException(status_code=400, detail="OTP must be {OTP_LENGTH} digits long.")
        
        if not otp.isdigit():
            raise HTTPException(status_code=400, detail="OTP must contain only numbers.")
        
        
def get_otp_service(
        db: Session = Depends(get_db),
        communication_service: CommunicationService = Depends(get_communication_service),
        user_service: UserService = Depends(get_user_service)) -> OTPService:
    return OTPService(db,communication_service, user_service)
