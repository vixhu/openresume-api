from pydantic import BaseModel, constr

class PasswordPolicySettings(BaseModel):
    min_length: int = 8
    max_length: int = 128
    require_uppercase: bool = True
    require_lowercase: bool = True
    require_number: bool = True
    require_special_char: bool = True
    allow_previous_passwords: int = 5
    max_attempts: int = 5
    lockout_duration_minutes: int = 15
    password_expiry_days: int = 90

class PasswordValidationRequest(BaseModel):
    password: constr(min_length=1)  

class PasswordValidationSuccess(BaseModel):
    password: constr(min_length=1)  
