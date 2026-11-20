from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Float, DateTime, JSON
from app.database.base import Base

class SimulationScenario(Base):
    __tablename__ = "simulation_scenarios"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100))
    num_jobs = Column(Integer, default=10)
    num_machines = Column(Integer, default=5)
    num_operations = Column(Integer, default=4)
    arrival_rate = Column(Float, default=1.0)
    processing_time_min = Column(Float, default=1.0)
    processing_time_max = Column(Float, default=10.0)
    breakdown_probability = Column(Float, default=0.05)
    maintenance_duration = Column(Float, default=5.0)
    urgent_job_probability = Column(Float, default=0.1)
    due_date_tightness = Column(Float, default=1.5)
    random_seed = Column(Integer, default=42)
    config = Column(JSON, default=dict)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

class SimulationResult(Base):
    __tablename__ = "simulation_results"
    id = Column(Integer, primary_key=True, index=True)
    scenario_id = Column(Integer, nullable=True)
    algorithm = Column(String(20))
    makespan = Column(Float)
    total_tardiness = Column(Float)
    machine_idle_time = Column(Float)
    avg_waiting_time = Column(Float)
    on_time_delivery_rate = Column(Float)
    machine_utilization = Column(Float)
    mean_cost = Column(Float, nullable=True)
    cvar_cost = Column(Float, nullable=True)
    schedule_data = Column(JSON, default=dict)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
