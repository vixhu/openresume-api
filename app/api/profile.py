from fastapi import APIRouter, Depends
from app.schemas.certifications import CertificationCreate, CertificationUpdate
from app.schemas.educations import EducationCreate, EducationUpdate
from app.schemas.experiences import ExperienceCreate, ExperienceUpdate
from app.schemas.projects import ProjectCreate, ProjectUpdate
from app.schemas.skills import SkillCreate
from app.services import profile_service
from app.services.token_service import oauth2_scheme
from app.services.profile_service import ProfileService, get_profile_service

router = APIRouter(prefix="/profile", tags=["Profile API"])

@router.get("/")
def view_resume(token: str = Depends(oauth2_scheme), profile_service: ProfileService = Depends(get_profile_service)):
    return profile_service.view_resume(token)


@router.post("/summaries")
def add_summary(summary, token: str = Depends(oauth2_scheme), profile_service: ProfileService = Depends(get_profile_service)):
    return profile_service.add_summary(summary, token)

@router.put("/summaries/{summary_id}")
def add_summary(summary_id, summary, token: str = Depends(oauth2_scheme), profile_service: ProfileService = Depends(get_profile_service)):
    return profile_service.update_summary(summary_id, summary, token)


@router.post("/educations")
def add_education(education: EducationCreate, token: str = Depends(oauth2_scheme), profile_service: ProfileService = Depends(get_profile_service)):
    return profile_service.add_education(education, token)

@router.put("/educations/{education_id}")
def update_education(education_id: int, education: EducationUpdate, token: str = Depends(oauth2_scheme), profile_service: ProfileService = Depends(get_profile_service)):
    return profile_service.update_education(education_id, education, token)

@router.delete("/educations/{education_id}")
def delete_education(education_id: int, token: str = Depends(oauth2_scheme), profile_service: ProfileService = Depends(get_profile_service)):
    return profile_service.delete_education(education_id, token)


@router.post("/experiences")
def add_experience(experience: ExperienceCreate, token: str = Depends(oauth2_scheme), profile_service: ProfileService = Depends(get_profile_service)):
    return profile_service.add_experience(experience, token)

@router.put("/experiences/{experience_id}")
def update_experience(experience_id, experience: ExperienceUpdate, token: str = Depends(oauth2_scheme), profile_service: ProfileService = Depends(get_profile_service)):
    return profile_service.update_experience(experience_id, experience, token)

@router.delete("/experiences/{experience_id}")
def delete_experience(experience_id: int, token: str = Depends(oauth2_scheme), profile_service: ProfileService = Depends(get_profile_service)):
    return profile_service.delete_experience(experience_id, token)


@router.post("/projects")
def add_projects(project: ProjectCreate, token: str = Depends(oauth2_scheme), profile_service: ProfileService = Depends(get_profile_service)):
    return profile_service.add_project(project, token)

@router.put("/projects/{project_id}")
def update_projects(project_id, project: ProjectUpdate, token: str = Depends(oauth2_scheme), profile_service: ProfileService = Depends(get_profile_service)):
    return profile_service.update_project(project_id, project, token)

@router.delete("/projects/{project_id}")
def delete_projects(project_id: int, token: str = Depends(oauth2_scheme), profile_service: ProfileService = Depends(get_profile_service)):
    return profile_service.delete_project(project_id, token)


@router.post("/skills")
def add_skill(skill: SkillCreate, token: str = Depends(oauth2_scheme), profile_service: ProfileService = Depends(get_profile_service)):
    return profile_service.add_skill(skill, token)

@router.delete("/skills/{skill_id}")
def delete_skill(skill_id: int, token: str = Depends(oauth2_scheme), profile_service: ProfileService = Depends(get_profile_service)):
    return profile_service.delete_skill(skill_id, token)


@router.post("/certifications")
def add_certification(certification: CertificationCreate, token: str = Depends(oauth2_scheme), profile_service: ProfileService = Depends(get_profile_service)):
    return profile_service.add_certification(certification, token)

@router.put("/certifications/{certification_id}")
def update_certification(certification_id, certification: CertificationUpdate, token: str = Depends(oauth2_scheme), profile_service: ProfileService = Depends(get_profile_service)):
    return profile_service.update_certification(certification_id, certification, token)

@router.delete("/certifications/{certification_id}")
def delete_certification(certification_id: int, token: str = Depends(oauth2_scheme), profile_service: ProfileService = Depends(get_profile_service)):
    return profile_service.delete_certification(certification_id, token)



@router.post("/achievements")
def add_achievement(certification: CertificationCreate, token: str = Depends(oauth2_scheme), profile_service: ProfileService = Depends(get_profile_service)):
    return profile_service.add_achievement(achievement, token)

@router.put("/achievements/{achievement_id}")
def update_achievement(achievement_id, certification: CertificationUpdate, token: str = Depends(oauth2_scheme), profile_service: ProfileService = Depends(get_profile_service)):
    return profile_service.update_achievement(achievement_id, update_achievement, token)

@router.delete("/achievements/{achievement_id}")
def delete_achievement(achievement_id: int, token: str = Depends(oauth2_scheme), profile_service: ProfileService = Depends(get_profile_service)):
    return profile_service.delete_achievement(achievement_id, token)