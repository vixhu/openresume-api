import secrets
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

OTP_EXPIRY_MINUTES = 10
NO_OF_DIGITS = 6
USER_NOT_FOUND_ERROR = "User not found"

OTP_TYPE_EMAIL = "Email"
OTP_LENGTH = 6

class OTPService:

    def __init__(self, db: Session,
                communication_service: CommunicationService
                ):
        self.db = db
        self.communication_service=communication_service

    @staticmethod
    def generate_otp() -> str:
        return str(secrets.randbelow(10 ** NO_OF_DIGITS)).zfill(NO_OF_DIGITS)


    async def process_otp(self, otp_type: str, user) -> OTPResponse:
        otp = self.generate_otp()
        expiry_time = datetime.now() + timedelta(minutes=OTP_EXPIRY_MINUTES)
        new_otp = OTPCode(
            user_id=user.id,
            otp_code=otp,
            otp_type=otp_type,
            created_at=datetime.now(),
            created_by=1,
            expires_at=expiry_time,
            is_used=False
        )

        self.db.add(new_otp)
        self.db.commit()
        if otp_type == OTP_TYPE_EMAIL:
            email = user.email 
            firstname = user.firstname
            await self.communication_service._send_sms_via_email(email,firstname,otp)
            
        return OTPResponse(
            message=f"OTP sent successfully to {otp_type}",
            userId=user.id)


    def verify_otp(self, otp_type: str, user: UserCreate, otp_code: str) -> OTPResponse:
        self.check_otp_validity(otp_code)
        otp_record = self.db.query(OTPCode).filter(
            and_(
                OTPCode.user_id == user.id,
                OTPCode.otp_type == otp_type,
                OTPCode.otp_code == otp_code,
                OTPCode.is_used == False,
                OTPCode.expires_at > datetime.now()
            )
        ).first()
        if not otp_record:
            raise HTTPException(status_code=400, detail="Invalid or expired OTP")
        otp_record.is_used = True
        otp_record.updated_at = datetime.now()

        if otp_type == OTP_TYPE_EMAIL:
            user.is_email_verified = True
            
        self.invalidate_unused_otp(otp_type, User.id)
        self.db.commit()
        return OTPResponse(
            message=f"{otp_type} verified successfully",
            userId=user.id
        )


    def invalidate_unused_otp(self, otp_type: str, user_id: int):
        last_otp_code = self.db.query(OTPCode).filter(
            OTPCode.user_id == user_id
        ).order_by(desc(OTPCode.id)).first()

        query = self.db.query(OTPCode).filter(
            OTPCode.user_id == user_id,
            OTPCode.is_used == False,
            OTPCode.otp_type == otp_type,
            OTPCode.created_at < datetime.now()
        )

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
        communication_service: CommunicationService = Depends(get_communication_service)) -> OTPService:
    return OTPService(db,communication_service)
