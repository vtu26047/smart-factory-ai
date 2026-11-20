from pydantic import BaseModel
from typing import List
from app.models.machine import MachineStatus

class CapabilityResponse(BaseModel):
    id: int
    operation_type: str
    model_config = {"from_attributes": True}

class MachineCreate(BaseModel):
    name: str
    machine_type: str
    processing_speed: float = 1.0
    capabilities: List[str] = []

class MachineUpdate(BaseModel):
    name: str | None = None
    machine_type: str | None = None
    processing_speed: float | None = None
    status: MachineStatus | None = None
    is_available: bool | None = None

class MachineResponse(BaseModel):
    id: int
    machine_id: str
    name: str
    machine_type: str
    processing_speed: float
    status: MachineStatus
    is_available: bool
    utilization: float
    total_operating_time: float
    total_idle_time: float
    capabilities: List[CapabilityResponse] = []
    model_config = {"from_attributes": True}
