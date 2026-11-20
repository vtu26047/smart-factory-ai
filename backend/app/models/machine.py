import enum
from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Float, DateTime, Enum as SAEnum, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from app.database.base import Base

class MachineStatus(str, enum.Enum):
    AVAILABLE = "available"
    BUSY = "busy"
    IDLE = "idle"
    BREAKDOWN = "breakdown"
    MAINTENANCE = "maintenance"

class Machine(Base):
    __tablename__ = "machines"
    id = Column(Integer, primary_key=True, index=True)
    machine_id = Column(String(20), unique=True, index=True, nullable=False)
    name = Column(String(100), nullable=False)
    machine_type = Column(String(50), nullable=False)
    processing_speed = Column(Float, default=1.0)
    status = Column(SAEnum(MachineStatus), default=MachineStatus.AVAILABLE)
    is_available = Column(Boolean, default=True)
    utilization = Column(Float, default=0.0)
    total_operating_time = Column(Float, default=0.0)
    total_idle_time = Column(Float, default=0.0)
    estimated_completion_time = Column(Float, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    capabilities = relationship("MachineCapability", back_populates="machine", cascade="all, delete-orphan")

class MachineCapability(Base):
    __tablename__ = "machine_capabilities"
    id = Column(Integer, primary_key=True, index=True)
    machine_id = Column(Integer, ForeignKey("machines.id"), nullable=False)
    operation_type = Column(String(50), nullable=False)
    machine = relationship("Machine", back_populates="capabilities")
