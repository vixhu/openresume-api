from pydantic import BaseModel
from datetime import datetime
from enum import Enum

class OTPTypeEnum(str, Enum):
    EMAIL = "EMAIL"

class OTPCreate(BaseModel):
    userId: int
    otpCode: str
    otpType: OTPTypeEnum
    expiresAt: datetime

class OTPResponse(BaseModel):
    message: str
    userId: int