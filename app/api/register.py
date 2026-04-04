from fastapi import APIRouter, Cookie, Depends, Response
from app.schemas.logins import UserLogin
from app.schemas.otp_codes import OTPCreate
from app.schemas.password_reset_tokens import PasswordResetTokenCreate, ResetPasswordRequest, VerifyTokenRequest
from app.services.token_service import oauth2_scheme
from app.schemas.password_policy_settings import PasswordValidationRequest
from app.schemas.users import UserCreate
from app.services.auth_service import AuthService, get_auth_service

router = APIRouter(prefix="/auth", tags=["Authentication API"])

@router.post("/register")
async def register(user_create: UserCreate, auth_service: AuthService = Depends(get_auth_service)):
    return await auth_service.register_user(user_create)

