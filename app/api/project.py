from fastapi import APIRouter, Depends
from app.schemas.projects import ProjectCreate, ProjectUpdate
from app.services.token_service import oauth2_scheme
from app.services.profile_service import ProfileService, get_profile_service

router = APIRouter(prefix="/projects", tags=["Projects API"])


@router.post("/")
def add_projects(project: ProjectCreate, token: str = Depends(oauth2_scheme), profile_service: ProfileService = Depends(get_profile_service)):
    return profile_service.add_project(project, token)

@router.put("/{project_id}")
def update_projects(project_id, project: ProjectUpdate, token: str = Depends(oauth2_scheme), profile_service: ProfileService = Depends(get_profile_service)):
    return profile_service.update_project(project_id, project, token)

@router.delete("/{project_id}")
def delete_projects(project_id: int, token: str = Depends(oauth2_scheme), profile_service: ProfileService = Depends(get_profile_service)):
    return profile_service.delete_project(project_id, token)