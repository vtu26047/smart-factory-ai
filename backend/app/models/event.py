import enum
from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Float, DateTime, Enum as SAEnum, ForeignKey, JSON, Text
from app.database.base import Base

class EventType(str, enum.Enum):
    MACHINE_BREAKDOWN = "machine_breakdown"
    URGENT_JOB = "urgent_job"
    PROCESSING_DELAY = "processing_delay"
    MAINTENANCE = "maintenance"
    RESCHEDULING = "rescheduling"
    JOB_ARRIVAL = "job_arrival"
    JOB_COMPLETED = "job_completed"

class ManufacturingEvent(Base):
    __tablename__ = "manufacturing_events"
    id = Column(Integer, primary_key=True, index=True)
    event_type = Column(SAEnum(EventType), nullable=False)
    event_time = Column(Float, nullable=False)
    description = Column(Text)
    affected_job_id = Column(String(20), nullable=True)
    affected_machine_id = Column(String(20), nullable=True)
    event_metadata = Column(JSON, default=dict)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

class MaintenanceRecord(Base):
    __tablename__ = "maintenance_records"
    id = Column(Integer, primary_key=True, index=True)
    machine_id = Column(Integer, ForeignKey("machines.id"), nullable=False)
    start_time = Column(Float, nullable=False)
    duration = Column(Float, nullable=False)
    maintenance_type = Column(String(50), default="scheduled")
    notes = Column(Text)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
