from pydantic import BaseModel
from datetime import datetime

class PasswordResetTokenCreate(BaseModel):
    userId: int
    resetToken: str
    expiresAt: datetime

class VerifyTokenRequest(BaseModel):
    token: str
    otp: int

class ResetPasswordRequest(BaseModel):
    password: str