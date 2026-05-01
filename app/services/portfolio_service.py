from datetime import datetime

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
from app.models.users import User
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
        
        experiences = self.db.query(Experience).filter(Experience.user_id == user.id, Experience.is_active == True).order_by(desc(Experience.from_date)).all()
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
                "isPublic": experience.is_public
            })

        educations = self.db.query(Education).filter(Education.user_id == user.id,Education.is_active == True).order_by(desc(Education.from_date)).all()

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
                "isPublic": education.is_public
            })

        achievements = self.db.query(Achievement).filter(Achievement.user_id == user.id, Achievement.is_active == True).order_by(desc(Achievement.date)).all()
        achievement_list=[]
        for achievement in achievements:
            achievement_list.append({
                "id": achievement.id,
                "achievementName": achievement.achievement_name,
                "date": achievement.date,
                "isPublic": achievement.is_public
            })

        skills = self.db.query(Skill).filter(Skill.user_id == user.id).order_by(asc(Skill.skill_name))
        skill_list=[]
        for skill in skills:
            skill_list.append({
                "id": skill.id,
                "skillName": skill.skill_name,
                "isPublic": skill.is_public
            })

        projects = self.db.query(Project).filter(Project.user_id == user.id, Project.is_active == True).order_by(desc(Project.from_date)).all()
        project_list=[]
        for project in projects:
            project_list.append({
                "id": project.id,
                "projectName": project.project_name,
                "projectUrl": project.project_url,
                "description": project.description,
                "fromDate": project.from_date,
                "toDate": project.to_date if project.to_date else None,
                "isPublic": project.is_public
            })

        certifications = self.db.query(Certification).filter(Certification.user_id == user.id, Certification.is_active == True).order_by(asc(Certification.course_name)).all()
        certification_list=[]
        for certification in certifications:
            certification_list.append({
                "id": certification.id,
                "courseName": certification.course_name,
                "issuedBy": certification.issued_by,
                "certificateUrl": certification.certificate_url,
                "isPublic": certification.is_public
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

    def view_portfolio_items(self, token):
        user = self.user_service.get_user_from_token(token)

        summary = self.db.query(Summary).filter(Summary.user_id == user.id).first()
        profile = self.db.query(Profile).filter(Profile.user_id == user.id).first()

        experiences = self.db.query(Experience).filter(
            Experience.user_id == user.id,
            Experience.is_active == True,
            Experience.is_public == 1
        ).order_by(desc(Experience.from_date)).all()

        educations = self.db.query(Education).filter(
            Education.user_id == user.id,
            Education.is_active == True,
            Education.is_public == 1
        ).order_by(desc(Education.from_date)).all()

        projects = self.db.query(Project).filter(
            Project.user_id == user.id,
            Project.is_active == True,
            Project.is_public == 1
        ).order_by(desc(Project.from_date)).all()

        skills = self.db.query(Skill).filter(
            Skill.user_id == user.id,
            Skill.is_public == 1
        ).order_by(asc(Skill.skill_name)).all()

        achievements = self.db.query(Achievement).filter(
            Achievement.user_id == user.id,
            Achievement.is_active == True,
            Achievement.is_public == 1
        ).order_by(desc(Achievement.date)).all()

        certifications = self.db.query(Certification).filter(
            Certification.user_id == user.id,
            Certification.is_active == True,
            Certification.is_public == 1
        ).order_by(asc(Certification.course_name)).all()

        def format_contact_details(profile):
            if not profile:
                return ""

            parts = [
                f"Mobile: {profile.mobile}" if profile.mobile else None,
                f"GitHub: {profile.github_url}" if profile.github_url else None,
                f"LinkedIn: {profile.linkedin_url}" if profile.linkedin_url else None,
                f"Twitter: {profile.twitter_url}" if profile.twitter_url else None,
                f"Behance: {profile.behance_url}" if profile.behance_url else None,
            ]
            return ", ".join([part for part in parts if part])

        education_records = []
        for education in educations:
            university = self.db.query(University).filter(University.id == education.university).first()
            stream = self.db.query(Stream).filter(Stream.id == education.stream).first()
            degree_level = self.db.query(DegreeLevel).filter(DegreeLevel.id == education.degree_level).first()

            education_records.append({
                "id": education.id,
                "degreeLevel": degree_level.level_name if degree_level else "Unknown Degree",
                "stream": stream.stream_name if stream else "Unknown Stream",
                "university": university.name if university else "Unknown University",
                "fromDate": education.from_date,
                "toDate": education.to_date if education.to_date else None,
                "cgpa": education.cgpa if education.cgpa is not None else None,
                "isPublic": bool(education.is_public)
            })

        experience_records = [
            {
                "id": experience.id,
                "jobRole": experience.job_role,
                "company": experience.company,
                "description": experience.description,
                "fromDate": experience.from_date,
                "toDate": experience.to_date if experience.to_date else None,
                "location": experience.location if experience.location else None,
                "isPublic": bool(experience.is_public)
            }
            for experience in experiences
        ]

        project_records = [
            {
                "id": project.id,
                "projectName": project.project_name,
                "projectUrl": project.project_url,
                "description": project.description,
                "fromDate": project.from_date,
                "toDate": project.to_date if project.to_date else None,
                "isPublic": bool(project.is_public)
            }
            for project in projects
        ]

        skill_records = [
            {
                "id": skill.id,
                "skillName": skill.skill_name,
                "isPublic": bool(skill.is_public)
            }
            for skill in skills
        ]

        achievement_records = [
            {
                "id": achievement.id,
                "achievementName": achievement.achievement_name,
                "date": achievement.date,
                "isPublic": bool(achievement.is_public)
            }
            for achievement in achievements
        ]

        certification_records = [
            {
                "id": certification.id,
                "courseName": certification.course_name,
                "issuedBy": certification.issued_by,
                "certificateUrl": certification.certificate_url,
                "isPublic": bool(certification.is_public)
            }
            for certification in certifications
        ]

        categories = [
            {
                "id": 1,
                "category_name": "Summary",
                "subsections": [
                    {
                        "id": summary.id,
                        "summary": summary.summary
                    }
                ] if summary else []
            },
            {
                "id": 2,
                "category_name": "Experience",
                "subsections": experience_records
            },
            {
                "id": 3,
                "category_name": "Projects",
                "subsections": project_records
            },
            {
                "id": 4,
                "category_name": "Profile",
                "subsections": [
                    {
                        "id": profile.id,
                        "mobile": profile.mobile,
                        "githubURL": profile.github_url,
                        "linkedinURL": profile.linkedin_url,
                        "twitterURL": profile.twitter_url,
                        "behanceURL": profile.behance_url,
                        "description": format_contact_details(profile)
                    }
                ] if profile else []
            },
            {
                "id": 5,
                "category_name": "Skills",
                "subsections": skill_records
            },
            {
                "id": 6,
                "category_name": "Education",
                "subsections": education_records
            },
            {
                "id": 7,
                "category_name": "Achievements",
                "subsections": achievement_records
            },
            {
                "id": 8,
                "category_name": "Certifications",
                "subsections": certification_records
            }
        ]

        return categories

    def view_public_portfolio(self, username: str):
        user = self.db.query(User).filter(User.username == username).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        if not user.is_page_active:
            raise HTTPException(status_code=403, detail="Profile is inactive")

        summary = self.db.query(Summary).filter(Summary.user_id == user.id).first()
        profile = self.db.query(Profile).filter(Profile.user_id == user.id).first()

        experiences = self.db.query(Experience).filter(
            Experience.user_id == user.id,
            Experience.is_active == True,
            Experience.is_public == 1
        ).order_by(desc(Experience.from_date)).all()

        educations = self.db.query(Education).filter(
            Education.user_id == user.id,
            Education.is_active == True,
            Education.is_public == 1
        ).order_by(desc(Education.from_date)).all()

        projects = self.db.query(Project).filter(
            Project.user_id == user.id,
            Project.is_active == True,
            Project.is_public == 1
        ).order_by(desc(Project.from_date)).all()

        skills = self.db.query(Skill).filter(
            Skill.user_id == user.id,
            Skill.is_public == 1
        ).order_by(asc(Skill.skill_name)).all()

        achievements = self.db.query(Achievement).filter(
            Achievement.user_id == user.id,
            Achievement.is_active == True,
            Achievement.is_public == 1
        ).order_by(desc(Achievement.date)).all()

        certifications = self.db.query(Certification).filter(
            Certification.user_id == user.id,
            Certification.is_active == True,
            Certification.is_public == 1
        ).order_by(asc(Certification.course_name)).all()

        def format_contact_details(profile):
            if not profile:
                return ""

            parts = [
                f"Mobile: {profile.mobile}" if profile.mobile else None,
                f"GitHub: {profile.github_url}" if profile.github_url else None,
                f"LinkedIn: {profile.linkedin_url}" if profile.linkedin_url else None,
                f"Twitter: {profile.twitter_url}" if profile.twitter_url else None,
                f"Behance: {profile.behance_url}" if profile.behance_url else None,
            ]
            return ", ".join([part for part in parts if part])

        education_records = []
        for education in educations:
            university = self.db.query(University).filter(University.id == education.university).first()
            stream = self.db.query(Stream).filter(Stream.id == education.stream).first()
            degree_level = self.db.query(DegreeLevel).filter(DegreeLevel.id == education.degree_level).first()

            education_records.append({
                "id": education.id,
                "degreeLevel": degree_level.level_name if degree_level else "Unknown Degree",
                "stream": stream.stream_name if stream else "Unknown Stream",
                "university": university.name if university else "Unknown University",
                "fromDate": education.from_date,
                "toDate": education.to_date if education.to_date else None,
                "cgpa": education.cgpa if education.cgpa is not None else None,
                "isPublic": bool(education.is_public)
            })

        experience_records = [
            {
                "id": experience.id,
                "jobRole": experience.job_role,
                "company": experience.company,
                "description": experience.description,
                "fromDate": experience.from_date,
                "toDate": experience.to_date if experience.to_date else None,
                "location": experience.location if experience.location else None,
                "isPublic": bool(experience.is_public)
            }
            for experience in experiences
        ]

        project_records = [
            {
                "id": project.id,
                "projectName": project.project_name,
                "projectUrl": project.project_url,
                "description": project.description,
                "fromDate": project.from_date,
                "toDate": project.to_date if project.to_date else None,
                "isPublic": bool(project.is_public)
            }
            for project in projects
        ]

        skill_records = [
            {
                "id": skill.id,
                "skillName": skill.skill_name,
                "isPublic": bool(skill.is_public)
            }
            for skill in skills
        ]

        achievement_records = [
            {
                "id": achievement.id,
                "achievementName": achievement.achievement_name,
                "date": achievement.date,
                "isPublic": bool(achievement.is_public)
            }
            for achievement in achievements
        ]

        certification_records = [
            {
                "id": certification.id,
                "courseName": certification.course_name,
                "issuedBy": certification.issued_by,
                "certificateUrl": certification.certificate_url,
                "isPublic": bool(certification.is_public)
            }
            for certification in certifications
        ]

        categories = [
            {
                "id": 1,
                "category_name": "Summary",
                "subsections": [
                    {
                        "id": summary.id,
                        "summary": summary.summary
                    }
                ] if summary else []
            },
            {
                "id": 2,
                "category_name": "Experience",
                "subsections": experience_records
            },
            {
                "id": 3,
                "category_name": "Projects",
                "subsections": project_records
            },
            {
                "id": 4,
                "category_name": "Profile",
                "subsections": [
                    {
                        "id": profile.id,
                        "mobile": profile.mobile,
                        "githubURL": profile.github_url,
                        "linkedinURL": profile.linkedin_url,
                        "twitterURL": profile.twitter_url,
                        "behanceURL": profile.behance_url,
                        "description": format_contact_details(profile)
                    }
                ] if profile else []
            },
            {
                "id": 5,
                "category_name": "Skills",
                "subsections": skill_records
            },
            {
                "id": 6,
                "category_name": "Education",
                "subsections": education_records
            },
            {
                "id": 7,
                "category_name": "Achievements",
                "subsections": achievement_records
            },
            {
                "id": 8,
                "category_name": "Certifications",
                "subsections": certification_records
            }
        ]

        return categories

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
    
    def toggle_item_visibility(self, token, section: str, item_id: int, is_public: bool):
        user = self.user_service.get_user_from_token(token)
        
        model_map = {
            "projects": Project,
            "skills": Skill,
            "experiences": Experience,
            "educations": Education,
            "achievements": Achievement,
            "certifications": Certification,
        }
        
        model = model_map.get(section)
        if not model:
            raise HTTPException(status_code=400, detail="Invalid section")
        
        item = self.db.query(model).filter(model.id == item_id, model.user_id == user.id).first()
        
        if not item:
            raise HTTPException(status_code=404, detail=f"{section.capitalize()} item not found")
        
        item.is_public = 1 if is_public else 0
        item.updated_by = user.id
        item.updated_at = datetime.utcnow()
        
        self.db.commit()
        
        return {
            "section": section,
            "itemId": item_id,
            "isPublic": is_public
        }
    

def get_portfolio_service(db : Session = Depends(get_db),
                        user_service: UserService = Depends(get_user_service),
                        validation_service: ValidationService  =Depends(get_validation_service),
                        token_service: TokenService  =Depends(get_token_service)) -> PortfolioService:
    return PortfolioService(db, user_service, validation_service, token_service)

