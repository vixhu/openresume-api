from sqlalchemy import Column, Integer, String, Date, DateTime, Boolean
from sqlalchemy.sql import func
from app.database import Base

class Experience(Base):
    __tablename__ = "experiences"

    id = Column(Integer, primary_key=True, autoincrement=True)

    user_id = Column(Integer, nullable=False)

    job_role = Column(String(100), nullable=False)
    company = Column(String(100), nullable=False)
    description = Column(String(500), nullable=True)

    from_date = Column(Date, nullable=False)
    to_date = Column(Date, nullable=True)  

    location = Column(String(50), nullable=False)

    is_active = Column(Boolean, default=True, nullable=False)
    is_public = Column(Integer, nullable=False, default=1)

    created_at = Column(DateTime, nullable=False, default=func.now())
    created_by = Column(Integer, nullable=False)

    updated_at = Column(DateTime, nullable=True, onupdate=func.now())
    updated_by = Column(Integer, nullable=True)
