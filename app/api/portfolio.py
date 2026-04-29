from fastapi import APIRouter, Depends
from app.services.portfolio_service import PortfolioService, get_portfolio_service
from app.services.token_service import oauth2_scheme

router = APIRouter(prefix="/portfolio", tags=["Portfolio API"])

@router.get("/items")
def view_portfolio_items(token: str = Depends(oauth2_scheme), portfolio_service: PortfolioService = Depends(get_portfolio_service)):
    return portfolio_service.view_portfolio_items(token)

@router.get("/templates")
def view_templates(token: str = Depends(oauth2_scheme), portfolio_service: PortfolioService = Depends(get_portfolio_service)):
    return portfolio_service.view_templates(token)










