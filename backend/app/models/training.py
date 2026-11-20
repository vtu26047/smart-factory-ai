import enum
from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Float, DateTime, Enum as SAEnum, JSON, Boolean, Text
from app.database.base import Base

class TrainingStatus(str, enum.Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"

class TrainingRun(Base):
    __tablename__ = "training_runs"
    id = Column(Integer, primary_key=True, index=True)
    algorithm = Column(String(20), nullable=False)
    status = Column(SAEnum(TrainingStatus), default=TrainingStatus.PENDING)
    config = Column(JSON, default=dict)
    total_timesteps = Column(Integer, default=0)
    current_timesteps = Column(Integer, default=0)
    num_episodes = Column(Integer, default=0)
    mean_reward = Column(Float, nullable=True)
    mean_cost = Column(Float, nullable=True)
    cvar_cost = Column(Float, nullable=True)
    training_duration = Column(Float, nullable=True)
    reward_history = Column(JSON, default=list)
    cost_history = Column(JSON, default=list)
    cvar_history = Column(JSON, default=list)
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    completed_at = Column(DateTime, nullable=True)

class TrainedModel(Base):
    __tablename__ = "trained_models"
    id = Column(Integer, primary_key=True, index=True)
    training_run_id = Column(Integer, nullable=True)
    algorithm = Column(String(20), nullable=False)
    version = Column(String(20))
    model_path = Column(String(500))
    is_active = Column(Boolean, default=False)
    timesteps_trained = Column(Integer, default=0)
    mean_reward = Column(Float, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
