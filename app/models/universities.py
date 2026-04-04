from sqlalchemy import Column, Integer, String, Text
from app.database import Base


class University(Base):
    __tablename__ = "universities"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(150), nullable=True)
    country = Column(String(100), nullable=True)
    urls = Column(Text, nullable=True)
    country_code = Column(String(10), nullable=True)
    domains = Column(Text, nullable=True)