from sqlalchemy import Column, Integer, String, DateTime, Boolean, Enum
from sqlalchemy.sql import func
import enum
from app.database import Base

class OTPType(str, enum.Enum):
    MOBILE = "MOBILE"
    EMAIL = "EMAIL"

class OTPCode(Base):
    __tablename__ = "otp_codes"

    id = Column(Integer, primary_key=True, autoincrement=True)

    user_id = Column(Integer, nullable=False)

    otp_code = Column(String(6),nullable=False)

    otp_type = Column(Enum(OTPType), nullable=False)

    expires_at = Column(DateTime, nullable=False)

    is_used = Column(Boolean, nullable=False, default=False)

    created_at = Column(DateTime, nullable=False, default=func.now())
    created_by = Column(Integer, nullable=False)
