from sqlalchemy import Column, Integer, String, DateTime, Date
from sqlalchemy.sql import func
from app.database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)

    username = Column(String(16), unique=True, nullable=False)
    firstname = Column(String(100), nullable=False)
    lastname = Column(String(100), nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    dob = Column(Date, nullable=True) 
    gender = Column(String(1), nullable=False, default="M") 
    password = Column(String(100), nullable=False)
    is_email_verified = Column(Integer, nullable=False, default=0)
    is_page_active = Column(Integer, nullable=False, default=0)
    template_id = Column(Integer, nullable=False, default=1)
    is_active = Column(Integer, nullable=False, default=1)
    is_admin = Column(Integer, nullable=False, default=0)
    profile_image_url = Column(String(255), nullable=True)
    avatar_type = Column(String(20), nullable=True, default="dicebear")

    created_at = Column(DateTime, nullable=False, default=func.now())

    updated_by = Column(Integer, nullable=True)
    updated_at = Column(DateTime, nullable=True, onupdate=func.now())