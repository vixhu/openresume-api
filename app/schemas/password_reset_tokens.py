from pydantic import BaseModel

class PasswordResetTokenCreate(BaseModel):
    email: str

class VerifyTokenRequest(BaseModel):
    token: str
    otp: str

class ResetPasswordRequest(BaseModel):
    newPassword: str
    resetToken: str