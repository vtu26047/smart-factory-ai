from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional, Dict, Any
from app.database.base import get_db
from app.models.event import ManufacturingEvent, EventType, MaintenanceRecord
from app.models.machine import Machine, MachineStatus
from app.models.job import Job, Operation, JobPriority, JobStatus
from app.scheduling.rescheduling import ReschedulingEngine
from app.core.deps import get_current_user, require_planner
from app.models.user import User
import time

router = APIRouter(prefix="/disruptions", tags=["Disruptions"])


@router.get("/events")
def list_disruption_events(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    events = db.query(ManufacturingEvent).order_by(ManufacturingEvent.created_at.desc()).limit(50).all()
    return [
        {
            "id": e.id,
            "event_type": e.event_type.value,
            "event_time": e.event_time,
            "description": e.description,
            "affected_machine_id": e.affected_machine_id,
            "affected_job_id": e.affected_job_id,
            "metadata": e.event_metadata,
            "created_at": e.created_at.isoformat() if e.created_at else None,
        }
        for e in events
    ]


@router.post("/breakdown")
def trigger_machine_breakdown(
    machine_id: str,
    repair_duration: float = 12.0,
    reschedule: bool = True,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_planner),
):
    machine = db.query(Machine).filter(Machine.machine_id == machine_id).first()
    if not machine:
        raise HTTPException(status_code=404, detail="Machine not found")

    machine.status = MachineStatus.BREAKDOWN
    machine.is_available = False

    event = ManufacturingEvent(
        event_type=EventType.MACHINE_BREAKDOWN,
        event_time=time.time(),
        description=f"CRITICAL DISRUPTION: Unplanned machine breakdown on {machine.name} ({machine_id}).",
        affected_machine_id=machine_id,
        event_metadata={"repair_duration": repair_duration},
    )
    db.add(event)
    db.commit()

    reschedule_result = None
    if reschedule:
        reschedule_result = ReschedulingEngine.trigger_rescheduling(
            disruption_type="machine_breakdown",
            disruption_details={"machine_id": machine_id, "repair_duration": repair_duration},
            current_schedule_entries=[],
            algorithm="ppo_cvar",
            db_session=db,
        )

    return {
        "status": "success",
        "message": f"Breakdown injected for {machine_id}",
        "reschedule_result": reschedule_result,
    }


@router.post("/urgent-job")
def inject_urgent_job(
    name: str = "EMERGENCY: Turbine Shaft Replacement",
    customer: str = "Defense Aerospace",
    due_delta: float = 25.0,
    reschedule: bool = True,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_planner),
):
    count = db.query(Job).count()
    job_id = f"J{count + 1:03d}-URG"

    job = Job(
        job_id=job_id,
        name=name,
        customer_name=customer,
        arrival_time=0.0,
        due_date=due_delta,
        priority=JobPriority.URGENT,
        status=JobStatus.PENDING,
    )
    db.add(job)
    db.flush()

    # Route: Cutting -> Drilling -> Inspection
    ops_data = [("Cutting", ["cutting"], 3.5), ("Drilling", ["drilling"], 3.0), ("Inspection", ["inspection"], 2.0)]
    prev_id = None
    for seq, (op_name, caps, pt) in enumerate(ops_data):
        op = Operation(
            operation_id=f"{job_id}-OP{seq+1:02d}",
            job_id=job.id,
            sequence_number=seq + 1,
            name=op_name,
            eligible_machine_types=caps,
            processing_time=pt,
            setup_time=0.3,
            predecessor_operation_id=prev_id,
            status="pending",
        )
        db.add(op)
        db.flush()
        prev_id = op.id

    event = ManufacturingEvent(
        event_type=EventType.URGENT_JOB,
        event_time=time.time(),
        description=f"PRIORITY INTERRUPT: Urgent job {name} ({job_id}) inserted with deadline {due_delta}h.",
        affected_job_id=job_id,
        event_metadata={"customer": customer, "due_date": due_delta},
    )
    db.add(event)
    db.commit()

    reschedule_result = None
    if reschedule:
        reschedule_result = ReschedulingEngine.trigger_rescheduling(
            disruption_type="urgent_job",
            disruption_details={"job_id": job_id, "name": name, "customer": customer},
            current_schedule_entries=[],
            algorithm="ppo_cvar",
            db_session=db,
        )

    return {
        "status": "success",
        "job_id": job_id,
        "message": f"Urgent job {job_id} scheduled",
        "reschedule_result": reschedule_result,
    }


@router.post("/delay")
def trigger_processing_delay(
    job_id: str,
    operation_id: str,
    delay_hours: float = 6.0,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_planner),
):
    op = db.query(Operation).filter(Operation.operation_id == operation_id).first()
    if not op:
        raise HTTPException(status_code=404, detail="Operation not found")

    op.processing_time += delay_hours
    event = ManufacturingEvent(
        event_type=EventType.PROCESSING_DELAY,
        event_time=time.time(),
        description=f"PROCESS EXCEEDANCE: Operation {operation_id} delayed by {delay_hours}h due to tool wear.",
        affected_job_id=job_id,
        event_metadata={"additional_delay": delay_hours},
    )
    db.add(event)
    db.commit()

    return {"status": "success", "operation_id": operation_id, "new_processing_time": op.processing_time}
