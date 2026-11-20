from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Float, DateTime, JSON
from app.database.base import Base

class AlgorithmComparison(Base):
    __tablename__ = "algorithm_comparisons"
    id = Column(Integer, primary_key=True, index=True)
    experiment_name = Column(String(100))
    num_scenarios = Column(Integer)
    random_seed = Column(Integer)
    scenario_config = Column(JSON, default=dict)
    results = Column(JSON, default=dict)
    summary = Column(JSON, default=dict)
    status = Column(String(20), default="pending")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    completed_at = Column(DateTime, nullable=True)
