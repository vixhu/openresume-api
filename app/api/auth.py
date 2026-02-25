from fastapi import APIRouter, Depends
from app.services.token_service import oauth2_scheme
from app.schemas.password_policy_settings import PasswordValidationRequest
from app.schemas.users import UserCreate
from app.services.auth_service import AuthService, get_auth_service


router = APIRouter(prefix="/auth", tags=["Authentication API"])

@router.post("/register")
def register(user_create: UserCreate, auth_service: AuthService = Depends(get_auth_service)):
    return auth_service.register_user(user_create)

# @router.post("/password-policy-check")
# def password_policy_check(password_request: PasswordValidationRequest,
#                           token: str = Depends(oauth2_scheme),
#                           auth_service: AuthService = Depends(get_auth_service)):
#     return auth_service.check_password_policy(password_request.password)

@router.post("/login")
def login(email: str, password: str , auth_service: AuthService = Depends(get_auth_service)):
    return auth_service.login(email, password)