from pydantic import BaseModel
from datetime import datetime

class PasswordResetTokenCreate(BaseModel):
    user_id: int
    reset_token: str
    expires_at: datetime

class PasswordResetTokenResponse(BaseModel):
    id: int
    user_id: int
    reset_token: str
    expires_at: datetime
    is_used: bool

class VerifyTokenRequest(BaseModel):
    token: str
    otp: int

class ResetPasswordRequest(BaseModel):
    password: str