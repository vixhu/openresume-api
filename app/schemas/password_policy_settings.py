from pydantic import BaseModel, constr

class PasswordPolicySettings(BaseModel):
    minLength: int = 8
    maxLength: int = 128
    requireUppercase: bool = True
    requireLowercase: bool = True
    requireNumber: bool = True
    requireSpecialChar: bool = True
    allowPreviousPasswords: int = 5
    maxAttempts: int = 5
    lockoutDurationMinutes: int = 15
    passwordExpiryDays: int = 90

class PasswordValidationRequest(BaseModel):
    password: constr(min_length=1)  

class PasswordValidationSuccess(BaseModel):
    password: constr(min_length=1)  
