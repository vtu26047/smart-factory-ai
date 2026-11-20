from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Float, DateTime, JSON
from app.database.base import Base

class AgentMessage(Base):
    __tablename__ = "agent_messages"
    id = Column(Integer, primary_key=True, index=True)
    sender = Column(String(50), nullable=False)
    recipient = Column(String(50), nullable=False)
    message_type = Column(String(50))
    payload = Column(JSON, default=dict)
    simulation_time = Column(Float, default=0.0)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
