from sqlalchemy import Column, Integer, String, DateTime, Boolean
from sqlalchemy.sql import func
from app.database import Base

class Template(Base):
    __tablename__ = "templates"

    id = Column(Integer, primary_key=True, autoincrement=True)

    name = Column(String(200), nullable=False, unique=True)

    preview_image = Column(String(200), unique=True, nullable=True)

    template_path = Column(String(200), nullable=True)
    is_active = Column(Boolean, nullable=True)

    created_at = Column(DateTime, nullable=False, default=func.now())
    created_by = Column(Integer, nullable=False)
