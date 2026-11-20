import enum
from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Float, DateTime, Enum as SAEnum, ForeignKey, JSON
from sqlalchemy.orm import relationship
from app.database.base import Base

class ScheduleStatus(str, enum.Enum):
    ACTIVE = "active"
    SUPERSEDED = "superseded"
    ARCHIVED = "archived"

class Schedule(Base):
    __tablename__ = "schedules"
    id = Column(Integer, primary_key=True, index=True)
    algorithm = Column(String(20), nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    makespan = Column(Float, nullable=True)
    total_tardiness = Column(Float, nullable=True)
    machine_utilization = Column(Float, nullable=True)
    status = Column(SAEnum(ScheduleStatus), default=ScheduleStatus.ACTIVE)
    scenario_config = Column(JSON, default=dict)
    entries = relationship("ScheduleEntry", back_populates="schedule", cascade="all, delete-orphan")

class ScheduleEntry(Base):
    __tablename__ = "schedule_entries"
    id = Column(Integer, primary_key=True, index=True)
    schedule_id = Column(Integer, ForeignKey("schedules.id"), nullable=False)
    job_id = Column(String(20))
    operation_id = Column(String(30))
    machine_id = Column(String(20))
    start_time = Column(Float, nullable=False)
    end_time = Column(Float, nullable=False)
    processing_time = Column(Float)
    priority = Column(String(20))
    status = Column(String(20), default="scheduled")
    schedule = relationship("Schedule", back_populates="entries")
