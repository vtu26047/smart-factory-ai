from pydantic import BaseModel
from typing import List, Optional
from app.models.job import JobPriority, JobStatus, OperationStatus

class OperationCreate(BaseModel):
    name: str
    sequence_number: int
    eligible_machine_types: List[str] = []
    processing_time: float
    setup_time: float = 0.0

class OperationResponse(BaseModel):
    id: int
    operation_id: str
    job_id: int
    sequence_number: int
    name: str | None = None
    eligible_machine_types: list = []
    processing_time: float
    setup_time: float
    status: OperationStatus
    assigned_machine_id: int | None = None
    start_time: float | None = None
    end_time: float | None = None
    model_config = {"from_attributes": True}

class JobCreate(BaseModel):
    name: str
    customer_name: str | None = None
    arrival_time: float = 0.0
    due_date: float
    priority: JobPriority = JobPriority.MEDIUM
    operations: List[OperationCreate] = []

class JobUpdate(BaseModel):
    name: str | None = None
    customer_name: str | None = None
    due_date: float | None = None
    priority: JobPriority | None = None
    status: JobStatus | None = None

class JobResponse(BaseModel):
    id: int
    job_id: str
    name: str
    customer_name: str | None = None
    arrival_time: float
    due_date: float
    priority: JobPriority
    status: JobStatus
    estimated_completion_time: float | None = None
    actual_completion_time: float | None = None
    total_tardiness: float
    operations: List[OperationResponse] = []
    model_config = {"from_attributes": True}
