from fastapi import APIRouter, Depends
from app.schemas.roles import RoleCreate
from app.services.role_service import RoleService, get_role_service
from app.services.token_service import TokenService
from app.services.token_service import oauth2_scheme

router = APIRouter(prefix="/role", tags=["Roles API"])

@router.get("/get-role/{id}")
def get_role_by_id(id: int , role_service: RoleService = Depends(get_role_service)):
    return role_service.get_role_by_id(id)

@router.post("/create-role")
def create_role(role_create: RoleCreate , role_service: RoleService = Depends(get_role_service), token: str = Depends(oauth2_scheme)):
    return role_service.create_role(role_create.role_name)