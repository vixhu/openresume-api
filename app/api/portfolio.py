from fastapi import APIRouter, Depends
from app.services.portfolio_service import PortfolioService, get_portfolio_service
from app.services.profile_service import ProfileService, get_profile_service
from app.services.token_service import oauth2_scheme
from app.schemas.portfolio import UpdateTemplateRequest
from app.schemas.visibility import ToggleVisibilityRequest

router = APIRouter(prefix="/portfolio", tags=["Portfolio API"])

@router.get("/")
def view_portfolio(token: str = Depends(oauth2_scheme), portfolio_service: PortfolioService = Depends(get_portfolio_service)):
    return portfolio_service.view_portfolio_items(token)

@router.get("/templates")
def view_templates(token: str = Depends(oauth2_scheme), portfolio_service: PortfolioService = Depends(get_portfolio_service)):
    return portfolio_service.view_templates(token)

@router.post("/update-template")
def update_template(
    request: UpdateTemplateRequest,
    token: str = Depends(oauth2_scheme),
    portfolio_service: PortfolioService = Depends(get_portfolio_service)):
    return portfolio_service.update_template(token, request.templateId)

@router.post("/toggle-visibility")
def toggle_item_visibility(
    request: ToggleVisibilityRequest,
    token: str = Depends(oauth2_scheme),
    portfolio_service: PortfolioService = Depends(get_portfolio_service)):
    return portfolio_service.toggle_item_visibility(token, request.section, request.itemId, request.isPublic)










