import datetime
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from database import Base

class Plant(Base):
    __tablename__ = "plants"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    species = Column(String, nullable=True)
    location = Column(String)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    
    logs = relationship("HealthLog", back_populates="plant")

class HealthLog(Base):
    __tablename__ = "health_logs"
    id = Column(Integer, primary_key=True, index=True)
    plant_id = Column(Integer, ForeignKey("plants.id"))
    image_path = Column(String)
    diagnosis = Column(Text)
    care_plan = Column(Text)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    plant = relationship("Plant", back_populates="logs")