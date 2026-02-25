


import datetime

from fastapi import Depends, HTTPException
from sqlalchemy import asc, case, desc
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.achievements import Achievement
from app.models.certifications import Certification
from app.models.educations import Education
from app.models.experiences import Experience
from app.models.profiles import Profile
from app.models.projects import Project
from app.models.skills import Skill
from app.models.summaries import Summary
from app.schemas.experiences import ExperienceCreate, ExperienceUpdate
from app.schemas.projects import ProjectCreate, ProjectUpdate
from app.services.user_service import UserService, get_user_service


class ProfileService:
    def __init__(self, db,
                 user_service: UserService):
        self.db = db
        self.user_service = user_service

    def view_resume(self, token):
        user = self.user_service.get_user_from_token(token)
        summary = self.db.query(Summary).filter(Summary.user_id == user.id, Summary.is_active == True).first()
        if not summary:
            raise HTTPException(status_code=404, detail="Bio not found")
        
        user_data = {
            "firstName": user.firstname,
            "lastName": user.lastname,
            "email": user.email
        }
        
        experiences = self.db.query(Experience).filter(Experience.user_id == user.id, Experience.is_active == True).order_by(asc(Experience.from_date)).all()
        experience_list=[]
        for experience in experiences:
            experience_list.append({
                "jobRole": experience.job_role,
                "company": experience.company,
                "description": experience.description,
                "fromDate": experience.from_date,
                "toDate": experience.to_date if experience.to_date else None,
                "location": experience.location if experience.location else None
            })

        educations = self.db.query(Education).filter(Education.user_id == user.id,Education.is_active == True).order_by(
                    case(
                        (Education.degree_name == "High School", 1),
                        (Education.degree_name == "Higher Secondary", 2),
                        (Education.degree_name == "Bachelors", 3),
                        (Education.degree_name == "Masters", 4),
                        (Education.degree_name == "PHD", 5),
                        else_=6)).all()

        education_list=[]
        for education in educations:
            education_list.append({
                "degreeName": education.degree_name,
                "stream": education.stream,
                "university": education.university,
                "fromDate": education.from_date,
                "toDate": education.to_date if education.to_date else None,
                "cgpa": education.cgpa if education.cgpa else None
            })

        achievements = self.db.query(Achievement).filter(Achievement.user_id == user.id, Achievement.is_active == True).order_by(desc(Achievement.date)).all()
        achievement_list=[]
        for achievement in achievements:
            achievement_list.append({
                "achievementName": achievement.achievement_name,
                "date": achievement.date
            })

        skills = self.db.query(Skill).filter(Skill.user_id == user.id, Skill.is_active == True).order_by(asc(Skill.skill_name))
        skill_list=[]
        for skill in skills:
            skill_list.append({
                "skillName": skill.skill_name
            })

        projects = self.db.query(Project).filter(Project.user_id == user.id, Project.is_active == True).order_by(asc(Project.from_date)).all()
        project_list=[]
        for project in projects:
            project_list.append({
                "projectName": project.project_name,
                "projectUrl": project.project_url,
                "description": project.description,
                "fromDate": project.from_date,
                "toDate": project.to_date if project.to_date else None,
            })

        certifications = self.db.query(Certification).filter(Certification.user_id == user.id, Certification.is_active == True).order_by(asc(Certification.course_name)).all()
        certification_list=[]
        for certification in certifications:
            certification_list.append({
                "courseName": certification.course_name,
                "issuedBy": certification.issued_by,
                "certificateUrl": certification.certificate_url
            })

        profiles = self.db.query(Profile).filter(Profile.user_id == user.id).first()
        profile_list=[]
        for profile in profiles:
            profile_list.append({
                "mobile": profile.mobile,
                "githubUrl": profile.github_url,
                "linkedinUrl": profile.linkedin_url,
                "twitterUrl": profile.twitter_url,
                "behanceUrl": profile.behance_url
            })

        return{
            "user": user_data,
            "summary": summary,
            "experiences": experience_list,
            "projects": project_list,
            "profiles": profile_list,
            "skills": skill_list,
            "educations": education_list,
            "achievements": achievement_list
        }
    
    def add_summary(self, summary: str, token):
        user = self.user_service.get_user_from_token(token)
        if not summary:
            raise HTTPException(status_code=404, detail="User Summary not found")
        
        if len(summary) > 150:
            raise HTTPException(status_code=401, detail="Summary limit exceeded")
        
        create_summary = Summary(
                            user_id = user.id,
                            summary = summary
                            )
        
        self.db.add(create_summary)
        self.db.commit()
        return{
            "message": "Summary added successfully"
        }

    def update_summary(self, summary_id: int, summary, token):
        user = self.user_service.get_user_from_token(token)
                
        existing_summary = self.db.query(Summary).filter(Summary.id == summary_id).first()
        if not existing_summary:
            raise HTTPException(status_code=404, detail="User Summary not found")
        
        existing_summary.summary = summary
        existing_summary.updated_by = user.id
        existing_summary.updated_at = datetime.now()
        self.db.commit()

        return{
            "message": "Summary updated successfully"
        }
    

    def add_experience(self, experience_create: ExperienceCreate, token):
        user = self.user_service.get_user_from_token(token)

        if not experience_create.user_id:
            raise HTTPException(status_code=404, detail="Please enter the user id")
        if not experience_create.job_role:
            raise HTTPException(status_code=404, detail="Please enter the job role")
        if not experience_create.company:
            raise HTTPException(status_code=404, detail="Please enter the company")
        if not experience_create.from_date:
            raise HTTPException(status_code=404, detail="Please enter from date")
        if not experience_create.location:
            raise HTTPException(status_code=404, detail="Please enter the location")
    
        add_experience = Experience(
            user_id = experience_create.user_id,
            job_role = experience_create.job_role,
            company = experience_create.company,
            description = experience_create.description,
            from_date = experience_create.from_date,
            to_date = experience_create.to_date if experience_create.to_date else None,
            location = experience_create.location,
            created_by = user.id,
            created_at = datetime.now()
        )

        self.db.add(add_experience)
        self.db.commit()
        return{
            "message": "Experience added successfully"
        }
    
    def update_experience(self, experience_update: ExperienceUpdate , token):
        user = self.user_service.get_user_from_token(token)

        if not experience_update.id:
            raise HTTPException(status_code=404, detail="Please enter the experience id")
        
        experience = self.db.query(Experience).filter(Experience.id == experience_update.id).first()
        if not experience:
            raise HTTPException(status_code=404, detail="Experience not found")
        
        check = self.db.query(Experience).filter(Experience.id == experience_update.id, Experience.user_id == experience_update.user_id).first()
        if not check:
            raise HTTPException(status_code=404, detail="No record found")
        
        if not experience_update.job_role:
            raise HTTPException(status_code=404, detail="Please enter the job role")
        if not experience_update.company:
            raise HTTPException(status_code=404, detail="Please enter the company")
        if not experience_update.from_date:
            raise HTTPException(status_code=404, detail="Please enter from date")
        if not experience_update.location:
            raise HTTPException(status_code=404, detail="Please enter the location")
        
        experience.company = experience_update.company
        experience.description = experience_update.description
        experience.from_date = experience_update.from_date
        experience.to_date = experience_update.to_date
        experience.location = experience_update.location
        experience.updated_by = user.id
        experience.updated_at = datetime.now()

        self.db.commit()
        return{
            "message": "Experience updated successfully"
        }

    def delete_experience(self, experience_id: int, token):
        user = self.user_service.get_user_from_token(token)

        experience = self.db.query(Experience).filter(Experience.id == experience_id).first()
        if not experience:
            raise HTTPException(status_code=404, detail="Experience not found")

        experience.is_active = False
        experience.updated_by = user.id
        experience.updated_at = datetime.now()

        self.db.commit()
        return{
            "message": "Experience deleted successfully"
        }
    
    def add_project(self, project_create: ProjectCreate, token):
        user = self.user_service.get_user_from_token(token)

        if not project_create.user_id:
            raise HTTPException(status_code=404, detail="Please enter the user id")
        if not project_create.project_name:
            raise HTTPException(status_code=404, detail="Please enter the project name")
        if not project_create.description:
            raise HTTPException(status_code=404, detail="Please enter the description")
        if not project_create.from_date:
            raise HTTPException(status_code=404, detail="Please enter from date")
        
        add_project = Project(
            user_id = project_create.user_id,
            project_name = project_create.project_name,
            project_url = project_create.project_url,
            description = project_create.description,
            from_date = project_create.from_date ,
            to_date = project_create.to_date if project_create.to_date else None,
            created_by = user.id,
            created_at = datetime.now()
        )

        self.db.add(add_project)
        self.db.commit()
        return{
            "message": "Project added successfully"
        }
    
    def update_project(self, project_update: ProjectUpdate, token);
        user = self.user_service.get_user_from_token(token)

        if not project_update.id:
            raise HTTPException(status_code=404, detail="Please enter the project id")
        
        project = self.db.query(Project).filter(Project.id == project_update.id).first()
        if not project:
            raise HTTPException(status_code=404, detail="Project not found")
        
        check = self.db.query(Project).filter(Project.id == project_update.id, Project.user_id == project_update.user_id).first()
        if not check:
            raise HTTPException(status_code=404, detail="No record found")
        
        if not project_update.project_name:
            raise HTTPException(status_code=404, detail="Please enter the job role")
        if not project_update.description:
            raise HTTPException(status_code=404, detail="Please enter the company")
        if not project_update.from_date:
            raise HTTPException(status_code=404, detail="Please enter from date")
                
        project.project_name = project_update.project_name
        project.project_url = project_update.project_url
        project.description = project_update.description
        project.from_date = project_update.from_date
        project.to_date = project_update.to_date
        
        project.updated_by = user.id
        project.updated_at = datetime.now()

        self.db.commit()
        return{
            "message": "Project updated successfully"
        }
    
    def delete_project(self, project_id: int, token):
        user = self.user_service.get_user_from_token(token)

        project = self.db.query(Project).filter(Project.id == project_id).first()
        if not project:
            raise HTTPException(status_code=404, detail="Project not found")

        project.is_active = False
        project.updated_by = user.id
        project.updated_at = datetime.now()

        self.db.commit()
        return{
            "message": "Project deleted successfully"
        }



def get_profile_service(db : Session = Depends(get_db),
                        user_service: UserService = Depends(get_user_service)) -> ProfileService:
    return ProfileService(db, user_service)

