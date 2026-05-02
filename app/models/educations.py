from sqlalchemy import Column, Integer, String, Date, DateTime, Boolean, DECIMAL
from sqlalchemy.sql import func
from app.database import Base

class Education(Base):
    __tablename__ = "educations"

    id = Column(Integer, primary_key=True, autoincrement=True)

    user_id = Column(Integer, nullable=False)

    degree_level = Column(Integer, nullable=False)
    stream = Column(String(100), nullable=False)
    university = Column(String(200), nullable=False)

    from_date = Column(Date, nullable=False)
    to_date = Column(Date, nullable=True)

    cgpa = Column(DECIMAL(4, 2), nullable=True)

    is_active = Column(Boolean, nullable=False, default=True)
    is_public = Column(Integer, nullable=False, default=1)

    created_at = Column(DateTime, nullable=False, default=func.now())
    created_by = Column(Integer, nullable=False)

    updated_at = Column(DateTime, nullable=True, onupdate=func.now())
    updated_by = Column(Integer, nullable=True)
