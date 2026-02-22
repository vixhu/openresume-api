from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.sql import func
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

class Profile(Base):
    __tablename__ = "profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)

    user_id = Column(Integer, nullable=False, unique=True)

    mobile = Column(Integer, unique=True, nullable=True)

    github_url = Column(String(100), nullable=True)
    linkedin_url = Column(String(100), nullable=True)
    twitter_url = Column(String(100), nullable=True)
    behance_url = Column(String(100), nullable=True)

    created_at = Column(DateTime, nullable=False, default=func.now())
    created_by = Column(Integer, nullable=False)

    updated_at = Column(DateTime, nullable=True, onupdate=func.now())
    updated_by = Column(Integer, nullable=True)
