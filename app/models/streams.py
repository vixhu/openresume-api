from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base


class Stream(Base):
    __tablename__ = "streams"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    degree_level_id = Column(Integer, nullable=False)
    stream_name = Column(String(100), nullable=False, unique=True)

