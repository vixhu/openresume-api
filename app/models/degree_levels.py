from sqlalchemy import Column, Integer, String
from app.database import Base  


class DegreeLevel(Base):
    __tablename__ = "degree_levels"

    id = Column(Integer, primary_key=True, autoincrement=True)
    level_name = Column(String(45), nullable=True)