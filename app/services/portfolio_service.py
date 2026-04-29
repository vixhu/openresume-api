from fastapi import Depends, HTTPException
from sqlalchemy import asc, case, desc
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.achievements import Achievement
from app.models.certifications import Certification
from app.models.degree_levels import DegreeLevel
from app.models.educations import Education
from app.models.experiences import Experience
from app.models.profiles import Profile
from app.models.projects import Project
from app.models.skills import Skill
from app.models.streams import Stream
from app.models.summaries import Summary
from app.models.templates import Template
from app.models.universities import University
from app.services.token_service import TokenService, get_token_service
from app.services.user_service import UserService, get_user_service
from app.services.validation_service import ValidationService, get_validation_service


class PortfolioService:
    def __init__(self, db,
                 user_service: UserService,
                 validation_service: ValidationService,
                 token_service: TokenService):
        self.db = db
        self.user_service = user_service
        self.validation_service = validation_service
        self.token_service = token_service

    def view_portfolio(self, token):
        user = self.user_service.get_user_from_token(token)
        summary = self.db.query(Summary).filter(Summary.user_id == user.id).first()
        if not summary:
            raise HTTPException(status_code=404, detail="Bio not found")
        
        user_data = {
            "id": user.id,
            "firstName": user.firstname,
            "lastName": user.lastname,
            "email": user.email,
            "gender": user.gender,
            "username": user.username
        }
        
        experiences = self.db.query(Experience).filter(Experience.user_id == user.id, Experience.is_active == True).order_by(asc(Experience.from_date)).all()
        experience_list=[]
        for experience in experiences:
            experience_list.append({
                "id": experience.id,
                "jobRole": experience.job_role,
                "company": experience.company,
                "description": experience.description,
                "fromDate": experience.from_date,
                "toDate": experience.to_date if experience.to_date else None,
                "location": experience.location if experience.location else None,
                "is_public": experience.is_public
            })

        educations = self.db.query(Education).filter(Education.user_id == user.id,Education.is_active == True).order_by(
                    case(
                        (Education.degree_level == 1, 1),
                        (Education.degree_level == 2, 2),
                        (Education.degree_level == 3, 3),
                        (Education.degree_level == 4, 4),
                        (Education.degree_level == 5, 5),
                        else_=6)).all()

        education_list = []
        for education in educations:
            univ = self.db.query(University).filter(University.id == education.university).first()
            university_name = univ.name if univ else "Unknown University"
            
            stream_obj = self.db.query(Stream).filter(Stream.id == education.stream).first()
            stream_name = stream_obj.stream_name if stream_obj else "Unknown Stream"
            
            d_level = self.db.query(DegreeLevel).filter(DegreeLevel.id == education.degree_level).first()
            degree_level_name = d_level.level_name if d_level else "Unknown Degree Level"
            
            education_list.append({
                "id": education.id,
                "degreeLevel": degree_level_name,
                "stream": stream_name,
                "university": university_name,
                "fromDate": education.from_date,
                "toDate": education.to_date if education.to_date else None,
                "cgpa": education.cgpa if education.cgpa else None,
                "is_public": experience.is_public
            })

        achievements = self.db.query(Achievement).filter(Achievement.user_id == user.id, Achievement.is_active == True).order_by(desc(Achievement.date)).all()
        achievement_list=[]
        for achievement in achievements:
            achievement_list.append({
                "id": achievement.id,
                "achievementName": achievement.achievement_name,
                "date": achievement.date,
                "is_public": experience.is_public
            })

        skills = self.db.query(Skill).filter(Skill.user_id == user.id).order_by(asc(Skill.skill_name))
        skill_list=[]
        for skill in skills:
            skill_list.append({
                "id": skill.id,
                "skillName": skill.skill_name,
                "is_public": experience.is_public
            })

        projects = self.db.query(Project).filter(Project.user_id == user.id, Project.is_active == True).order_by(asc(Project.from_date)).all()
        project_list=[]
        for project in projects:
            project_list.append({
                "id": project.id,
                "projectName": project.project_name,
                "projectUrl": project.project_url,
                "description": project.description,
                "fromDate": project.from_date,
                "toDate": project.to_date if project.to_date else None,
                "is_public": experience.is_public
            })

        certifications = self.db.query(Certification).filter(Certification.user_id == user.id, Certification.is_active == True).order_by(asc(Certification.course_name)).all()
        certification_list=[]
        for certification in certifications:
            certification_list.append({
                "id": certification.id,
                "courseName": certification.course_name,
                "issuedBy": certification.issued_by,
                "certificateUrl": certification.certificate_url,
                "is_public": experience.is_public
            })

        profiles = self.db.query(Profile).filter(Profile.user_id == user.id).first()
        profile_list = {
            "id": profiles.id if profiles else None,
            "mobile" : profiles.mobile if profiles else None,
            "githubURL" : profiles.github_url if profiles else None,
            "linkedinURL" : profiles.linkedin_url if profiles else None,
            "twitterURL" : profiles.twitter_url if profiles else None,
            "behanceURL" : profiles.behance_url if profiles else None,
            "isActive": bool(user.is_page_active)
        }
        
        

        return{
            "user": user_data,
            "templateId": user.template_id,
            "summary": {
                "id": summary.id,
                "summary": summary.summary
            },
            "experiences": experience_list,
            "projects": project_list,
            "profiles": profile_list,
            "skills": skill_list,
            "educations": education_list,
            "achievements": achievement_list,
            "certifications": certification_list
        }
    

    def view_templates(self, token):
        self.user_service.get_user_from_token(token)

        templates = self.db.query(Template).filter(Template.is_active == True).all()

        return {
            "data": [
                {
                    "id": t.id,
                    "name": t.name,
                    "preview_image": t.preview_image,
                    "template_path": t.template_path,
                    "created_at": t.created_at
                }
                for t in templates
            ]
        }
    
    

def get_portfolio_service(db : Session = Depends(get_db),
                        user_service: UserService = Depends(get_user_service),
                        validation_service: ValidationService  =Depends(get_validation_service),
                        token_service: TokenService  =Depends(get_token_service)) -> PortfolioService:
    return PortfolioService(db, user_service, validation_service, token_service)

