import datetime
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
from app.models.universities import University
from app.models.users import User
from app.schemas.achievements import AchievementCreate, AchievementUpdate
from app.schemas.certifications import CertificationCreate, CertificationUpdate
from app.schemas.educations import EducationCreate, EducationUpdate
from app.schemas.experiences import ExperienceCreate, ExperienceUpdate
from app.schemas.profiles import ProfileCreate, ProfileUpdate
from app.schemas.projects import ProjectCreate, ProjectUpdate
from app.schemas.skills import SkillCreate
from app.services.token_service import TokenService, get_token_service
from app.services.user_service import UserService, get_user_service
from app.services.validation_service import ValidationService, get_validation_service


class ProfileService:
    def __init__(self, db,
                 user_service: UserService,
                 validation_service: ValidationService,
                 token_service: TokenService):
        self.db = db
        self.user_service = user_service
        self.validation_service = validation_service
        self.token_service = token_service

    def _build_resume_data(self, user, include_private=False):
        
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
        
        # Experiences
        exp_query = self.db.query(Experience).filter(Experience.user_id == user.id, Experience.is_active == True)
        if not include_private:
            exp_query = exp_query.filter(Experience.is_public == 1)
        experiences = exp_query.order_by(asc(Experience.from_date)).all()
        experience_list = []
        for experience in experiences:
            experience_list.append({
                "id": experience.id,
                "jobRole": experience.job_role,
                "company": experience.company,
                "description": experience.description,
                "fromDate": experience.from_date,
                "toDate": experience.to_date if experience.to_date else None,
                "location": experience.location if experience.location else None,
                "isPublic": bool(experience.is_public)
            })

        # Educations
        edu_query = self.db.query(Education).filter(Education.user_id == user.id, Education.is_active == True)
        if not include_private:
            edu_query = edu_query.filter(Education.is_public == 1)
        educations = edu_query.order_by(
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
                "isPublic": bool(education.is_public)
            })

        # Achievements
        ach_query = self.db.query(Achievement).filter(Achievement.user_id == user.id, Achievement.is_active == True)
        if not include_private:
            ach_query = ach_query.filter(Achievement.is_public == 1)
        achievements = ach_query.order_by(desc(Achievement.date)).all()
        achievement_list = []
        for achievement in achievements:
            achievement_list.append({
                "id": achievement.id,
                "achievementName": achievement.achievement_name,
                "date": achievement.date,
                "isPublic": bool(achievement.is_public)
            })

        # Skills
        skill_query = self.db.query(Skill).filter(Skill.user_id == user.id)
        if not include_private:
            skill_query = skill_query.filter(Skill.is_public == 1)
        skills = skill_query.order_by(asc(Skill.skill_name))
        skill_list = []
        for skill in skills:
            skill_list.append({
                "id": skill.id,
                "skillName": skill.skill_name,
                "isPublic": bool(skill.is_public)
            })

        # Projects
        proj_query = self.db.query(Project).filter(Project.user_id == user.id, Project.is_active == True)
        if not include_private:
            proj_query = proj_query.filter(Project.is_public == 1)
        projects = proj_query.order_by(asc(Project.from_date)).all()
        project_list = []
        for project in projects:
            project_list.append({
                "id": project.id,
                "projectName": project.project_name,
                "projectUrl": project.project_url,
                "description": project.description,
                "fromDate": project.from_date,
                "toDate": project.to_date if project.to_date else None,
                "isPublic": bool(project.is_public)
            })

        # Certifications
        cert_query = self.db.query(Certification).filter(Certification.user_id == user.id, Certification.is_active == True)
        if not include_private:
            cert_query = cert_query.filter(Certification.is_public == 1)
        certifications = cert_query.order_by(asc(Certification.course_name)).all()
        certification_list = []
        for certification in certifications:
            certification_list.append({
                "id": certification.id,
                "courseName": certification.course_name,
                "issuedBy": certification.issued_by,
                "certificateUrl": certification.certificate_url,
                "isPublic": bool(certification.is_public)
            })

        # Profiles
        profiles = self.db.query(Profile).filter(Profile.user_id == user.id).first()
        profile_list = {
            "id": profiles.id if profiles else None,
            "mobile": profiles.mobile if profiles else None,
            "githubURL": profiles.github_url if profiles else None,
            "linkedinURL": profiles.linkedin_url if profiles else None,
            "twitterURL": profiles.twitter_url if profiles else None,
            "behanceURL": profiles.behance_url if profiles else None,
            "isActive": bool(user.is_page_active)
        }

        return {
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

    def view_resume(self, token):
        user = self.user_service.get_user_from_token(token)
        return self._build_resume_data(user, include_private=False)

    def view_edit_resume(self, token):
        user = self.user_service.get_user_from_token(token)
        return self._build_resume_data(user, include_private=True)
    
    def check_username_availability(self, username: str):
        username = self.db.query(User).filter(User.username == username).first()
        if username:
            raise HTTPException(status_code=400, detail="Username already taken")
        return{
            "message": "Username is available"
        }
    
    def get_university(self, search: str = None):
        query = self.db.query(University)

        if search:
            query = query.filter(University.name.ilike(f"{search}%"))

        universities = (
            query.order_by(University.name.asc())
            .limit(5)  
            .all()
        )

        return {
            "universities": [
                {
                    "id": u.id,
                    "name": u.name
                }
                for u in universities
            ]
        }
    
    def get_degree_levels(self):
        degree_levels = self.db.query(DegreeLevel).all()
        return {
            "universities": [
                {
                    "id": i.id,
                    "name": i.level_name
                }
                for i in degree_levels
            ]
        }
    
    def get_stream(self, degree_level):
        stream = self.db.query(Stream).filter(Stream.degree_level_id == degree_level).all()

        # if stream:
        #     query = query.filter(University.name.ilike(f"%{stream}%"))

        # stream = (
        #     query.order_by(Stream.name.asc())
        #     .limit(5)  # optional: limit results for autocomplete
        #     .all()
        # )

        return {
            "streams": [
                {
                    "id": s.id,
                    "name": s.stream_name
                }
                for s in stream
            ]
        }
    
    
    def add_summary(self, summary: str, token):
        user = self.user_service.get_user_from_token(token)

        if self.db.query(Summary).filter(Summary.user_id == user.id).first():
            raise HTTPException(status_code=400, detail="Summary already exists")
        
        self.validation_service.validate_summary(summary=summary)
        
        add_summary = Summary(
                            user_id = user.id,
                            summary = summary,
                            created_by = user.id,
                            created_at = datetime.utcnow())
        
        self.db.add(add_summary)
        self.db.commit()
        return{
            "message": "Summary added successfully"
        }

    def update_summary(self, summaryId: int, summary, token):
        user = self.user_service.get_user_from_token(token)
        if not summaryId:
            raise HTTPException(status_code=404, detail="Summary ID not found")
        
        self.validation_service.validate_summary(summary=summary)
                
        existing_summary = self.db.query(Summary).filter(Summary.id == summaryId, Summary.user_id == user.id).first()
        if not existing_summary:
            raise HTTPException(status_code=404, detail="Summary not found")
        
        existing_summary.summary = summary
        existing_summary.updated_by = user.id
        existing_summary.updated_at = datetime.utcnow()
        self.db.commit()

        return{
            "message": "Summary updated successfully"
        }
    

    def add_experience(self, experience: ExperienceCreate, token):
        user = self.user_service.get_user_from_token(token)

        self.validation_service.validate_experience(userId = user.id,
                                                    company = experience.company, 
                                                    jobRole = experience.jobRole, 
                                                    description = experience.description, 
                                                    fromDate = experience.fromDate,
                                                    toDate = experience.toDate,
                                                    location = experience.location)
    
        add_experience = Experience(
            user_id = user.id,
            job_role = experience.jobRole,
            company = experience.company,
            description = experience.description if experience.description else None,
            from_date = experience.fromDate,
            to_date = experience.toDate if experience.toDate else None,
            location = experience.location,
            created_by = user.id,
            created_at = datetime.utcnow()
        )

        self.db.add(add_experience)
        self.db.commit()
        return{
            "message": "Experience added successfully"
        }
    
    def update_experience(self, experienceId, experience: ExperienceUpdate , token):
        user = self.user_service.get_user_from_token(token)

        if not experienceId:
            raise HTTPException(status_code=404, detail="Experience ID not found")

        self.validation_service.validate_experience(userId = experience.userId,
                                                    company = experience.company, 
                                                    jobRole = experience.jobRole, 
                                                    description = experience.description, 
                                                    fromDate = experience.fromDate,
                                                    toDate = experience.toDate,
                                                    location = experience.location)
        
        experience_record = self.db.query(Experience).filter(Experience.id == experienceId, Experience.user_id == experience.userId).first()
        if not experience_record:
            raise HTTPException(status_code=400, detail="Experience not found")

        experience_record.company = experience.company
        experience_record.description = experience.description if experience.description else None
        experience_record.from_date = experience.fromDate
        experience_record.to_date = experience.toDate if experience.toDate else None
        experience_record.location = experience.location
        experience_record.updated_by = user.id
        experience_record.updated_at = datetime.utcnow()

        self.db.commit()
        return{
            "message": "Experience updated successfully"
        }

    def delete_experience(self, experienceId: int, token):
        user = self.user_service.get_user_from_token(token)
        if not experienceId:
            raise HTTPException(status_code=404, detail="Experience ID not found")

        experience = self.db.query(Experience).filter(Experience.id == experienceId, Experience.user_id == user.id).first()
        if not experience:
            raise HTTPException(status_code=404, detail="Experience not found")

        experience.is_active = False
        experience.updated_by = user.id
        experience.updated_at = datetime.utcnow()

        self.db.commit()
        return{
            "message": "Experience deleted successfully"
        }
    
    def add_project(self, project: ProjectCreate, token):
        user = self.user_service.get_user_from_token(token)

        self.validation_service.validate_project(userId = user.id,
                                                projectName= project.projectName, 
                                                projectURL= project.projectURL,
                                                description = project.description, 
                                                fromDate = project.fromDate,
                                                toDate = project.toDate)
        
        add_project = Project(
            user_id = user.id,
            project_name = project.projectName,
            project_url = project.projectURL if project.projectURL else None,
            description = project.description,
            from_date = project.fromDate ,
            to_date = project.toDate if project.toDate else None,
            created_by = user.id,
            created_at = datetime.utcnow()
        )

        self.db.add(add_project)
        self.db.commit()
        return{
            "message": "Project added successfully"
        }
    
    def update_project(self, projectId, project: ProjectUpdate, token):
        user = self.user_service.get_user_from_token(token)

        if not projectId:
            raise HTTPException(status_code=404, detail="Projects ID not found")
        
        project_record = self.db.query(Project).filter(Project.id == projectId, Project.user_id == project.userId).first()
        if not project_record:
            raise HTTPException(status_code=404, detail="Project not found")
        
        self.validation_service.validate_project(userId = user.id,
                                                projectName= project.projectName, 
                                                projectURL= project.projectURL,
                                                description = project.description, 
                                                fromDate = project.fromDate,
                                                toDate = project.toDate)
                    
        project_record.project_name = project.projectName
        project_record.project_url = project.projectURL if project.projectURL else None
        project_record.description = project.description
        project_record.from_date = project.fromDate
        project_record.to_date = project.toDate if project.toDate else None
        
        project_record.updated_by = user.id
        project_record.updated_at = datetime.utcnow()

        self.db.commit()
        return{
            "message": "Project updated successfully"
        }
    
    def delete_project(self, projectId: int, token):
        user = self.user_service.get_user_from_token(token)

        if not projectId:
            raise HTTPException(status_code=404, detail="Projects ID not found")

        project = self.db.query(Project).filter(Project.id == projectId, Project.user_id == user.id).first()
        if not project:
            raise HTTPException(status_code=404, detail="Project not found")

        project.is_active = False
        project.updated_by = user.id
        project.updated_at = datetime.utcnow()

        self.db.commit()
        return{
            "message": "Project deleted successfully"
        }
    
    def add_education(self, education: EducationCreate, token):
        user = self.user_service.get_user_from_token(token)

        self.validation_service.validate_education(userId = user.id,
                                                    degreeLevel= education.degreeLevel, 
                                                    stream= education.stream,
                                                    university= education.university, 
                                                    fromDate = education.fromDate,
                                                    toDate = education.toDate,
                                                    cgpa = education.cgpa)
        
        add_education = Education(
            user_id = user.id,
            degree_level = education.degreeLevel,
            stream = education.stream,
            university = education.university,
            from_date = education.fromDate ,
            to_date = education.toDate if education.toDate else None,
            cgpa = education.cgpa if education.cgpa else None,
            created_by = user.id,
            created_at = datetime.utcnow()
        )

        self.db.add(add_education)
        self.db.commit()
        return{
            "message": "Education added successfully"
        }
    
    def update_education(self, educationId, education: EducationUpdate, token):
        user = self.user_service.get_user_from_token(token)

        if not educationId:
            raise HTTPException(status_code=404, detail="Education ID not found")
        
        education_record = self.db.query(Education).filter(Education.id == educationId, Education.user_id == education.userId).first()
        if not education_record:
            raise HTTPException(status_code=404, detail="No record found")
        
        if not education.degreeLevel:
            raise HTTPException(status_code=404, detail="Please enter the degree name")
        if not education.stream:
            raise HTTPException(status_code=404, detail="Please enter the stream")
        if not education.university:
                raise HTTPException(status_code=404, detail="Please enter the university")
        if not education.fromDate:
            raise HTTPException(status_code=404, detail="Please enter from date")
                
        education_record.degree_level = education.degreeLevel
        education_record.stream = education.stream
        education_record.university = education.university
        education_record.from_date = education.fromDate
        education_record.to_date = education.toDate if education.toDate else None
        education_record.cgpa = education.cgpa if education.cgpa else None
        
        education_record.updated_by = user.id
        education_record.updated_at = datetime.utcnow()

        self.db.commit()
        return{
            "message": "Education updated successfully"
        }
    
    def delete_education(self, educationId: int, token):
        user = self.user_service.get_user_from_token(token)

        if not educationId:
            raise HTTPException(status_code=404, detail="Education ID not found")

        education = self.db.query(Education).filter(Education.id == educationId, Education.user_id == user.id).first()
        if not education:
            raise HTTPException(status_code=404, detail="Education not found")

        education.is_active = False
        education.updated_by = user.id
        education.updated_at = datetime.utcnow()

        self.db.commit()
        return{
            "message": "Education deleted successfully"
        }
    
    def add_skill(self, skill: SkillCreate, token):
        user = self.user_service.get_user_from_token(token)

        if not skill.skillName:
            raise HTTPException(status_code=404, detail="Please enter the skill name")
        
        if self.db.query(Skill).filter(Skill.skill_name == skill.skillName, Skill.user_id == user.id).first():
            raise HTTPException(status_code=404, detail="Skill already exists")
                
        add_skill = Skill(
            user_id = user.id,
            skill_name = skill.skillName,
            created_by = user.id,
            created_at = datetime.utcnow()
        )

        self.db.add(add_skill)
        self.db.commit()
        return{
            "message": "Skill added successfully"
        }
    
    
    def delete_skill(self, skillId: int, token):
        user = self.user_service.get_user_from_token(token)

        skill = self.db.query(Skill).filter(Skill.id == skillId, Skill.user_id == user.id).first()
        if not skill:
            raise HTTPException(status_code=404, detail="Skill not found")

        self.db.delete(skill)
        
        self.db.commit()
        return{
            "message": "Skill deleted successfully"
        }
    
    def add_certification(self, certification: CertificationCreate, token):
        user = self.user_service.get_user_from_token(token)

        if not certification.courseName:
            raise HTTPException(status_code=404, detail="Please enter the degree name")
        if not certification.issuedBy:
            raise HTTPException(status_code=404, detail="Please enter the stream")
        
        if self.db.query(Certification).filter(
            Certification.user_id == user.id,
            Certification.course_name == certification.courseName,
            Certification.issued_by == certification.issuedBy
        ).first():
            raise HTTPException(status_code=400, detail="Certification already exists")
        
        add_certification = Certification(
            user_id = user.id,
            course_name = certification.courseName,
            certificate_url = certification.certificateURL,
            issued_by = certification.issuedBy,
            created_by = user.id,
            created_at = datetime.utcnow()
        )

        self.db.add(add_certification)
        self.db.commit()
        return{
            "message": "Certification added successfully"
        }
    
    def update_certification(self, certificationId, certification: CertificationUpdate, token):
        user = self.user_service.get_user_from_token(token)

        if not certificationId:
            raise HTTPException(status_code=404, detail="Please enter the Certification ID")
        
        certification_record = self.db.query(Certification).filter(Certification.id == certificationId).first()
        if not certification:
            raise HTTPException(status_code=404, detail="Certification not found")
        
        check = self.db.query(Certification).filter(Certification.id == certificationId, Certification.user_id == certification.userId).first()
        if not check:
            raise HTTPException(status_code=404, detail="No record found")
        
        if not certification.courseName:
            raise HTTPException(status_code=404, detail="Please enter the Course name")
        if not certification.issuedBy:
            raise HTTPException(status_code=404, detail="Please enter the Issued by")
        
        certification_record.course_name = certification.courseName
        certification_record.issued_by = certification.issuedBy
        certification_record.certificate_url = certification.certificateURL
        certification_record.updated_by = user.id
        certification_record.updated_at = datetime.utcnow()

        self.db.commit()
        return{
            "message": "Certification updated successfully"
        }
    
    def delete_certification(self, certificationId: int, token):
        user = self.user_service.get_user_from_token(token)

        certification = self.db.query(Certification).filter(Certification.id == certificationId, Certification.user_id == user.id).first()
        if not certification:
            raise HTTPException(status_code=404, detail="Certification not found")

        certification.is_active = False
        certification.updated_by = user.id
        certification.updated_at = datetime.utcnow()

        self.db.commit()
        return{                                        
            "message": "Certification deleted successfully"
        }


    def add_achievement(self, achievement: AchievementCreate, token):
        user = self.user_service.get_user_from_token(token)

        if not achievement.achievementName:
            raise HTTPException(status_code=404, detail="Please enter an Achievement Name")
        if not achievement.date:
            raise HTTPException(status_code=404, detail="Please enter the date")
        
        if self.db.query(Achievement).filter(
            Achievement.achievement_name == achievement.achievementName,
            Achievement.date == achievement.date
        ).first():
            raise HTTPException(status_code=400, detail="Achievement already exists")
        
        add_achievement = Achievement(
            user_id = user.id,
            achievement_name = achievement.achievementName,
            date = achievement.date,
            created_by = user.id,
            created_at = datetime.utcnow()
        )

        self.db.add(add_achievement)
        self.db.commit()
        return{
            "message": "Achievement added successfully"
        }
    
    def update_achievement(self, achievementId, achievement: AchievementUpdate, token):
        user = self.user_service.get_user_from_token(token)

        if not achievementId:
            raise HTTPException(status_code=404, detail="Please enter the Achievement ID")
        if not achievement.achievementName:
            raise HTTPException(status_code=404, detail="Please enter the Achievement Name")
        if not achievement.date:
            raise HTTPException(status_code=404, detail="Please enter the date")
        
        
        achievement_record = self.db.query(Achievement).filter(Achievement.id == achievementId).first()
        if not achievement_record:
            raise HTTPException(status_code=404, detail="Achievement not found")
        
        check = self.db.query(Achievement).filter(Achievement.id == achievementId, Achievement.user_id == user.id).first()
        if not check:
            raise HTTPException(status_code=404, detail="No record found")
        
        
        
        achievement_record.achievement_name = achievement.achievementName
        achievement_record.date = achievement.date
        achievement_record.updated_by = user.id
        achievement_record.updated_at = datetime.utcnow()

        self.db.commit()
        return{
            "message": "Achievement updated successfully"
        }
    
    def delete_achievement(self, achievementId: int, token):
        user = self.user_service.get_user_from_token(token)

        if not achievementId:
            raise HTTPException(status_code=404, detail="Please enter the Achievement ID")

        achievement = self.db.query(Achievement).filter(Achievement.id == achievementId, Achievement.user_id == user.id).first()
        if not achievement:
            raise HTTPException(status_code=404, detail="Achievement not found")

        achievement.is_active = False
        achievement.updated_by = user.id
        achievement.updated_at = datetime.utcnow()

        self.db.commit()
        return{
            "message": "Achievement deleted successfully"
        }
    

    def add_profile(self, profile: ProfileCreate, token):
        user = self.user_service.get_user_from_token(token)

        check = self.db.query(Profile).filter(Profile.user_id == user.id).first()
        if check:
            raise HTTPException(status_code=400, detail="Profile already exists")

        self.validation_service.validate_profile(profile.mobile, profile.githubURL, profile.linkedinURL, profile.twitterURL, profile.behanceURL)
        
        add_profile = Profile(
            user_id = user.id,
            mobile = profile.mobile,
            github_url = profile.githubURL,
            linkedin_url = profile.linkedinURL,
            twitter_url = profile.twitterURL,
            behance_url = profile.behanceURL,
            created_by = user.id,
            created_at = datetime.utcnow()
        )


        self.db.add(add_profile)
        self.db.commit()
        return{
            "message": "Profile added successfully"
        }
    
    def update_profile(self, profileId, profile: ProfileUpdate, token):
        user = self.user_service.get_user_from_token(token)

        if not profileId:
            raise HTTPException(status_code=404, detail="Please enter the Profile ID")
        
        profile_record = self.db.query(Profile).filter(Profile.id == profileId).first()
        if not profile_record:
            raise HTTPException(status_code=404, detail="Profile not found")

        if not self.db.query(Profile).filter(Profile.id == profileId, Profile.user_id == profile.userId).first():
            raise HTTPException(status_code=404, detail="Profile doesn't match with the user")
        
        self.validation_service.validate_profile(profile.mobile, profile.githubURL, profile.linkedinURL, profile.twitterURL, profile.behanceURL)
        
        profile_record.mobile = profile.mobile
        profile_record.github_url = profile.githubURL
        profile_record.linkedin_url = profile.linkedinURL
        profile_record.twitter_url = profile.twitterURL
        profile_record.behance_url = profile.behanceURL
        profile_record.updated_by = user.id
        profile_record.updated_at = datetime.utcnow()

        self.db.commit()
        return{
            "message": "Profile updated successfully"
        }
    
    # def delete_profile(self, profileId: int, token):
    #     user = self.user_service.get_user_from_token(token)

    #     if not profileId:
    #         raise HTTPException(status_code=404, detail="Please enter the Profile ID")

    #     profile = self.db.query(Profile).filter(Profile.id == profileId, Profile.user_id == user.id).first()
    #     if not profile:
    #         raise HTTPException(status_code=404, detail="Profile not found")

    #     profile.is_active = False
    #     profile.updated_by = user.id
    #     profile.updated_at = datetime.utcnow()

    #     self.db.commit()
    #     return{
    #         "message": "Profile deleted successfully"
    #     }

    def toggle_visibility(self, token):
        user = self.user_service.get_user_from_token(token)
        user.is_page_active = 1 if user.is_page_active == 0 else 0
        self.db.commit()
        return bool(user.is_page_active)


    def get_public_resume(self, username: str):
        user = self.db.query(User).filter(User.username == username).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        if not user.is_page_active:
            raise HTTPException(status_code=403, detail="Profile is inactive")
        
        profile = self.db.query(Profile).filter(Profile.user_id == user.id).first()
        if not profile:
            raise HTTPException(status_code=404, detail="Profile not found")
        
        # Reuse logic from view_resume but without token check
        summary = self.db.query(Summary).filter(Summary.user_id == user.id).first()
        
        user_data = {
            "firstName": user.firstname,
            "lastName": user.lastname,
            "username": user.username,
            "gender": user.gender
        }
        
        experiences = self.db.query(Experience).filter(Experience.user_id == user.id, Experience.is_active == True).order_by(asc(Experience.from_date)).all()
        experience_list=[]
        for experience in experiences:
            experience_list.append({
                "jobRole": experience.job_role,
                "company": experience.company,
                "description": experience.description,
                "fromDate": experience.from_date,
                "toDate": experience.to_date,
                "location": experience.location
            })

        educations = self.db.query(Education).filter(Education.user_id == user.id, Education.is_active == True).order_by(asc(Education.from_date)).all()
        education_list = []
        for education in educations:
            univ = self.db.query(University).filter(University.id == education.university).first()
            stream_obj = self.db.query(Stream).filter(Stream.id == education.stream).first()
            d_level = self.db.query(DegreeLevel).filter(DegreeLevel.id == education.degree_level).first()
            
            education_list.append({
                "degreeLevel": d_level.level_name if d_level else "Unknown",
                "stream": stream_obj.stream_name if stream_obj else "Unknown",
                "university": univ.name if univ else "Unknown",
                "fromDate": education.from_date,
                "toDate": education.to_date,
                "cgpa": education.cgpa
            })

        achievements = self.db.query(Achievement).filter(Achievement.user_id == user.id, Achievement.is_active == True).order_by(desc(Achievement.date)).all()
        achievement_list = [{"achievementName": a.achievement_name, "date": a.date} for a in achievements]

        skills = self.db.query(Skill).filter(Skill.user_id == user.id).order_by(asc(Skill.skill_name)).all()
        skill_list = [{"skillName": s.skill_name} for s in skills]

        projects = self.db.query(Project).filter(Project.user_id == user.id, Project.is_active == True).order_by(asc(Project.from_date)).all()
        project_list = [{
            "projectName": p.project_name,
            "projectUrl": p.project_url,
            "description": p.description,
            "fromDate": p.from_date,
            "toDate": p.to_date
        } for p in projects]

        certifications = self.db.query(Certification).filter(Certification.user_id == user.id, Certification.is_active == True).order_by(asc(Certification.course_name)).all()
        certification_list = [{
            "courseName": c.course_name,
            "issuedBy": c.issued_by,
            "certificateUrl": c.certificate_url
        } for c in certifications]

        profile_data = {
            "mobile": profile.mobile,
            "githubURL": profile.github_url,
            "linkedinURL": profile.linkedin_url,
            "twitterURL": profile.twitter_url,
            "behanceURL": profile.behance_url
        }

        return {
            "user": user_data,
            "templateId": user.template_id,
            "summary": {"summary": summary.summary if summary else ""},
            "experiences": experience_list,
            "projects": project_list,
            "profiles": profile_data,
            "skills": skill_list,
            "educations": education_list,
            "achievements": achievement_list,
            "certifications": certification_list
        }

def get_profile_service(db : Session = Depends(get_db),
                        user_service: UserService = Depends(get_user_service),
                        validation_service: ValidationService  =Depends(get_validation_service),
                        token_service: TokenService  =Depends(get_token_service)) -> ProfileService:
    return ProfileService(db, user_service, validation_service, token_service)

