from sqlalchemy import Column, Integer, String, DateTime
from database import Base
from datetime import datetime

class Article(Base):
    __tablename__ = "articles"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    summary = Column(String, nullable=False)
    category = Column(String, nullable=False)
    sentiment = Column(String, nullable=True)   # ✅ New field
    link = Column(String, nullable=True)
    published = Column(DateTime, default=datetime.utcnow)
