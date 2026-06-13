from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime

from app.database import Base


class ParkingLocation(Base):
    __tablename__ = "parking_locations"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    address = Column(String(500))
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    total_spaces = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)

    analyses = relationship("ParkingAnalysis", back_populates="location")
    usage_history = relationship("UsageHistory", back_populates="location")


class ParkingAnalysis(Base):
    __tablename__ = "parking_analysis"

    id = Column(Integer, primary_key=True, index=True)
    location_id = Column(Integer, ForeignKey("parking_locations.id"))
    video_path = Column(Text)
    status = Column(String(50))  # "empty", "wrongly_parked", "properly_parked"
    available_spaces = Column(Integer, default=0)
    total_detected = Column(Integer, default=0)
    confidence = Column(Float, default=0.0)
    analyzed_at = Column(DateTime, default=datetime.utcnow)

    location = relationship("ParkingLocation", back_populates="analyses")


class UsageHistory(Base):
    __tablename__ = "usage_history"

    id = Column(Integer, primary_key=True, index=True)
    location_id = Column(Integer, ForeignKey("parking_locations.id"))
    date_time = Column(DateTime, nullable=False)
    day_of_week = Column(Integer)  # 0=Monday, 6=Sunday
    hour = Column(Integer)
    available_spaces = Column(Integer)
    occupancy_rate = Column(Float)

    location = relationship("ParkingLocation", back_populates="usage_history")