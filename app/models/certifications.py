from sqlalchemy import Column, Integer, String, DateTime, Boolean
from sqlalchemy.sql import func
from app.database import Base

class Certification(Base):
    __tablename__ = "certifications"

    id = Column(Integer, primary_key=True, autoincrement=True)

    user_id = Column(Integer, nullable=False)

    course_name = Column(String(150), nullable=False)
    issued_by = Column(String(100), nullable=False)
    certificate_url = Column(String(255), nullable=True)

    is_active = Column(Boolean, nullable=False, default=True)
    is_public = Column(Integer, nullable=False, default=1)

    created_at = Column(DateTime, nullable=False, default=func.now())
    created_by = Column(Integer, nullable=False)
