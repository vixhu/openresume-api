from pydantic import BaseModel
from datetime import datetime
from enum import Enum

class OTPTypeEnum(str, Enum):
    EMAIL = "EMAIL"

class OTPCreate(BaseModel):
    user_id: int
    otp_code: str
    otp_type: OTPTypeEnum
    expires_at: datetime

class OTPResponse(BaseModel):
    message: str
    userId: int