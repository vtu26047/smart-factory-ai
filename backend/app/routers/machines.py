from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database.base import get_db
from app.models.machine import Machine, MachineCapability, MachineStatus
from app.models.event import ManufacturingEvent, EventType, MaintenanceRecord
from app.schemas.machine import MachineCreate, MachineUpdate, MachineResponse
from app.core.deps import get_current_user, require_planner
from app.models.user import User
import time

router = APIRouter(prefix="/machines", tags=["Machines"])


def _generate_machine_id(db: Session) -> str:
    count = db.query(Machine).count()
    return f"M{count + 1:02d}"


@router.get("", response_model=List[MachineResponse])
def list_machines(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return db.query(Machine).order_by(Machine.id.asc()).all()


@router.post("", response_model=MachineResponse)
def create_machine(data: MachineCreate, db: Session = Depends(get_db), current_user: User = Depends(require_planner)):
    machine_id = _generate_machine_id(db)
    machine = Machine(
        machine_id=machine_id,
        name=data.name,
        machine_type=data.machine_type,
        processing_speed=data.processing_speed,
        status=MachineStatus.AVAILABLE,
        is_available=True,
    )
    db.add(machine)
    db.flush()

    for cap in data.capabilities:
        db.add(MachineCapability(machine_id=machine.id, operation_type=cap))

    db.commit()
    db.refresh(machine)
    return machine


@router.get("/{machine_id}", response_model=MachineResponse)
def get_machine(machine_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    machine = db.query(Machine).filter(Machine.id == machine_id).first()
    if not machine:
        raise HTTPException(status_code=404, detail="Machine not found")
    return machine


@router.put("/{machine_id}", response_model=MachineResponse)
def update_machine(machine_id: int, update: MachineUpdate, db: Session = Depends(get_db), current_user: User = Depends(require_planner)):
    machine = db.query(Machine).filter(Machine.id == machine_id).first()
    if not machine:
        raise HTTPException(status_code=404, detail="Machine not found")

    for field, value in update.model_dump(exclude_none=True).items():
        setattr(machine, field, value)

    db.commit()
    db.refresh(machine)
    return machine


@router.delete("/{machine_id}")
def delete_machine(machine_id: int, db: Session = Depends(get_db), current_user: User = Depends(require_planner)):
    machine = db.query(Machine).filter(Machine.id == machine_id).first()
    if not machine:
        raise HTTPException(status_code=404, detail="Machine not found")
    if machine.status == MachineStatus.BUSY:
        raise HTTPException(status_code=400, detail="Cannot delete a busy machine")

    db.delete(machine)
    db.commit()
    return {"message": f"Machine {machine.machine_id} deleted successfully"}


@router.post("/{machine_id}/breakdown")
def trigger_breakdown(
    machine_id: int,
    repair_duration: float = 10.0,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_planner),
):
    machine = db.query(Machine).filter(Machine.id == machine_id).first()
    if not machine:
        raise HTTPException(status_code=404, detail="Machine not found")

    machine.status = MachineStatus.BREAKDOWN
    machine.is_available = False

    event = ManufacturingEvent(
        event_type=EventType.MACHINE_BREAKDOWN,
        event_time=time.time(),
        description=f"Unscheduled breakdown on {machine.name} ({machine.machine_id}). Estimated repair: {repair_duration}h.",
        affected_machine_id=machine.machine_id,
        event_metadata={"repair_duration": repair_duration},
    )
    db.add(event)
    db.commit()

    return {
        "status": "success",
        "message": f"Machine {machine.machine_id} flagged for emergency repair.",
        "repair_duration": repair_duration,
    }


@router.post("/{machine_id}/maintenance")
def schedule_maintenance(
    machine_id: int,
    start_time: float = 0.0,
    duration: float = 8.0,
    maintenance_type: str = "preventive",
    notes: str = "Regular lubrication and tool calibration.",
    db: Session = Depends(get_db),
    current_user: User = Depends(require_planner),
):
    machine = db.query(Machine).filter(Machine.id == machine_id).first()
    if not machine:
        raise HTTPException(status_code=404, detail="Machine not found")

    record = MaintenanceRecord(
        machine_id=machine.id,
        start_time=start_time,
        duration=duration,
        maintenance_type=maintenance_type,
        notes=notes,
    )
    db.add(record)
    machine.status = MachineStatus.MAINTENANCE
    machine.is_available = False

    event = ManufacturingEvent(
        event_type=EventType.MAINTENANCE,
        event_time=time.time(),
        description=f"Preventive maintenance scheduled on {machine.name} ({machine.machine_id}) for {duration}h.",
        affected_machine_id=machine.machine_id,
        event_metadata={"start_time": start_time, "duration": duration},
    )
    db.add(event)
    db.commit()

    return {
        "status": "success",
        "message": f"Maintenance scheduled on {machine.machine_id}.",
        "duration": duration,
    }
