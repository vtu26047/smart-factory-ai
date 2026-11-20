import enum
from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Float, DateTime, Enum as SAEnum, ForeignKey, JSON
from sqlalchemy.orm import relationship
from app.database.base import Base

class JobPriority(str, enum.Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"

class JobStatus(str, enum.Enum):
    PENDING = "pending"
    WAITING = "waiting"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    DELAYED = "delayed"
    CANCELLED = "cancelled"

class OperationStatus(str, enum.Enum):
    PENDING = "pending"
    WAITING = "waiting"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    DELAYED = "delayed"

class Job(Base):
    __tablename__ = "jobs"
    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(String(20), unique=True, index=True, nullable=False)
    name = Column(String(100), nullable=False)
    customer_name = Column(String(100))
    arrival_time = Column(Float, default=0.0)
    due_date = Column(Float, nullable=False)
    priority = Column(SAEnum(JobPriority), default=JobPriority.MEDIUM)
    status = Column(SAEnum(JobStatus), default=JobStatus.PENDING)
    estimated_completion_time = Column(Float, nullable=True)
    actual_completion_time = Column(Float, nullable=True)
    total_tardiness = Column(Float, default=0.0)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    operations = relationship("Operation", back_populates="job", cascade="all, delete-orphan", order_by="Operation.sequence_number")

class Operation(Base):
    __tablename__ = "operations"
    id = Column(Integer, primary_key=True, index=True)
    operation_id = Column(String(30), unique=True, index=True, nullable=False)
    job_id = Column(Integer, ForeignKey("jobs.id"), nullable=False)
    sequence_number = Column(Integer, nullable=False)
    name = Column(String(100))
    eligible_machine_types = Column(JSON, default=list)
    processing_time = Column(Float, nullable=False)
    setup_time = Column(Float, default=0.0)
    predecessor_operation_id = Column(Integer, ForeignKey("operations.id"), nullable=True)
    status = Column(SAEnum(OperationStatus), default=OperationStatus.PENDING)
    assigned_machine_id = Column(Integer, ForeignKey("machines.id"), nullable=True)
    start_time = Column(Float, nullable=True)
    end_time = Column(Float, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    job = relationship("Job", back_populates="operations")
    predecessor = relationship("Operation", remote_side="Operation.id", foreign_keys=[predecessor_operation_id])
