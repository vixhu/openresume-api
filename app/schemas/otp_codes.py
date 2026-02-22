from pydantic import BaseModel
from datetime import datetime
from enum import Enum

class OTPTypeEnum(str, Enum):
    MOBILE = "MOBILE"
    EMAIL = "EMAIL"

class OTPCreate(BaseModel):
    user_id: int
    otp_code: str
    otp_type: OTPTypeEnum
    expires_at: datetime

class OTPResponse(BaseModel):
    user_id: int
    otp_code: str
    otp_type: OTPTypeEnum
    expires_at: datetime
    is_used: bool
   