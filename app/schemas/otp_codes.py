from pydantic import BaseModel
from datetime import datetime
from enum import Enum

class OTPTypeEnum(str, Enum):
    EMAIL = "EMAIL"

class OTPCreate(BaseModel):
    token: str

class OTPVerifyCreate(BaseModel):
    token: str
    otpCode: str
    
class OTPResponse(BaseModel):
    message: str
    userId: int