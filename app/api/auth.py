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

@router.post("/password-policy-check")
def password_policy_check(password_request: PasswordValidationRequest,
                          token: str = Depends(oauth2_scheme),
                          auth_service: AuthService = Depends(get_auth_service)):
    return auth_service.check_password_policy(password_request.password)

@router.post("/verify-email")
def verify_email(token: str, auth_service: AuthService = Depends(get_auth_service)):
    return auth_service.verify_email(token)

# @router.post("/verify-email")
# def verify_otp_email(otp_verification: OTPCreate, auth_service: AuthService = Depends(get_auth_service)):
#     return auth_service.verify_otp_email(otp_verification.token, otp_verification.otpCode)

@router.post("/login")
def login(user_login: UserLogin, auth_service: AuthService = Depends(get_auth_service)):
    return auth_service.login(user_login.email, user_login.password)

@router.post("/refresh")
def get_refresh_token(refresh_token: str = Cookie(None), auth_service: AuthService = Depends(get_auth_service)):
    return auth_service.get_refresh_token(refresh_token)

@router.post("/logout")
def logout(response: Response):
    response.delete_cookie("refresh_token")
    return {"message": "Logged out"}

@router.post("/forgot-password")
async def forgot_password(password_request: PasswordResetTokenCreate, auth_service: AuthService= Depends(get_auth_service)):
    return await auth_service.forgot_password(password_request.email)

@router.post("/reset/verify-otp")
def verify_password_otp(verify_otp_request: VerifyTokenRequest,auth_service: AuthService= Depends(get_auth_service)):
    return auth_service.verify_password_otp(verify_otp_request.token, verify_otp_request.otp)

@router.post("/reset/reset-password")
def reset_password(password: ResetPasswordRequest,auth_service: AuthService= Depends(get_auth_service)):
    return auth_service.reset_password(password)


@router.post("/reset/resend-registration-otp")
async def resend_registration_otp(registration_otp: OTPCreate,auth_service: AuthService= Depends(get_auth_service)):
    subject = "OpenResume - Verify Your Email Address"
    return await auth_service.resend_otp(registration_otp, subject)

@router.post("/reset/resend-reset-otp")
def resend_reset_otp(reset_otp: OTPCreate,auth_service: AuthService= Depends(get_auth_service)):
    subject = "OpenResume - Reset Your Password"
    return auth_service.resend_otp(reset_otp, subject)

