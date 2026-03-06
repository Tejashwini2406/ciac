"""SQLAlchemy ORM models for the application."""
from datetime import datetime

from sqlalchemy import Column, DateTime, Integer, String, Text
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()


class Uplink(Base):
    __tablename__ = "uplinks"

    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False)
    topic = Column(String(256), nullable=False)
    payload = Column(Text, nullable=False)
