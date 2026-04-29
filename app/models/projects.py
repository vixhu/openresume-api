from sqlalchemy import Column, Integer, String, Date, DateTime, Boolean
from sqlalchemy.sql import func
from app.database import Base

class Project(Base):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, autoincrement=True)

    user_id = Column(Integer, nullable=False)

    project_name = Column(String(100), nullable=False)
    project_url = Column(String(1000), nullable=True)
    description = Column(String(2000), nullable=False)

    from_date = Column(Date, nullable=False)
    to_date = Column(Date, nullable=True)

    is_active = Column(Boolean, nullable=False, default=True)
    is_public = Column(Integer, nullable=False, default=1)

    created_at = Column(DateTime, nullable=False, default=func.now())
    created_by = Column(Integer, nullable=False)

    updated_at = Column(DateTime, nullable=True, onupdate=func.now())
    updated_by = Column(Integer, nullable=True)
