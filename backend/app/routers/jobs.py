from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database.base import get_db
from app.models.job import Job, Operation, JobStatus, JobPriority
from app.schemas.job import JobCreate, JobUpdate, JobResponse
from app.core.deps import get_current_user, require_planner
from app.models.user import User

router = APIRouter(prefix="/jobs", tags=["Jobs"])


def _generate_job_id(db: Session) -> str:
    count = db.query(Job).count()
    return f"J{count + 1:03d}"


@router.get("", response_model=List[JobResponse])
def list_jobs(
    skip: int = 0,
    limit: int = 100,
    status: Optional[str] = None,
    priority: Optional[str] = None,
    search: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = db.query(Job)
    if status:
        query = query.filter(Job.status == status)
    if priority:
        query = query.filter(Job.priority == priority)
    if search:
        query = query.filter(Job.name.ilike(f"%{search}%") | Job.customer_name.ilike(f"%{search}%"))
    return query.order_by(Job.id.asc()).offset(skip).limit(limit).all()


@router.post("", response_model=JobResponse)
def create_job(job_data: JobCreate, db: Session = Depends(get_db), current_user: User = Depends(require_planner)):
    job_id = _generate_job_id(db)
    job = Job(
        job_id=job_id,
        name=job_data.name,
        customer_name=job_data.customer_name,
        arrival_time=job_data.arrival_time,
        due_date=job_data.due_date,
        priority=job_data.priority,
        status=JobStatus.PENDING,
    )
    db.add(job)
    db.flush()

    prev_op_id = None
    for op_data in job_data.operations:
        op_id = f"{job_id}-OP{op_data.sequence_number:02d}"
        op = Operation(
            operation_id=op_id,
            job_id=job.id,
            sequence_number=op_data.sequence_number,
            name=op_data.name,
            eligible_machine_types=op_data.eligible_machine_types,
            processing_time=op_data.processing_time,
            setup_time=op_data.setup_time,
            predecessor_operation_id=prev_op_id,
            status="pending",
        )
        db.add(op)
        db.flush()
        prev_op_id = op.id

    db.commit()
    db.refresh(job)
    return job


@router.get("/{job_id}", response_model=JobResponse)
def get_job(job_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job


@router.put("/{job_id}", response_model=JobResponse)
def update_job(job_id: int, update: JobUpdate, db: Session = Depends(get_db), current_user: User = Depends(require_planner)):
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    for field, value in update.model_dump(exclude_none=True).items():
        setattr(job, field, value)

    db.commit()
    db.refresh(job)
    return job


@router.delete("/{job_id}")
def delete_job(job_id: int, db: Session = Depends(get_db), current_user: User = Depends(require_planner)):
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    if job.status == JobStatus.IN_PROGRESS:
        raise HTTPException(status_code=400, detail="Cannot delete an in-progress job")

    db.delete(job)
    db.commit()
    return {"message": f"Job {job.job_id} deleted successfully"}
