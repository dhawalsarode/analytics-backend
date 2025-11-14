from sqlalchemy import Column, Integer, String, TIMESTAMP, Text
from sqlalchemy.orm import declarative_base

Base = declarative_base()

class Event(Base):
    __tablename__ = "events"
    id = Column(Integer, primary_key=True)
    site_id = Column(String(255), nullable=False, index=True)
    event_type = Column(String(100), nullable=False)
    path = Column(String(1024))
    user_id = Column(String(255), index=True)
    timestamp = Column(TIMESTAMP(timezone=True), nullable=False)
    raw = Column(Text)
