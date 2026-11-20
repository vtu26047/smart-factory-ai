from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional, Dict, Any
from app.database.base import get_db
from app.models.schedule import Schedule, ScheduleEntry, ScheduleStatus
from app.scheduling.algorithms import run_schedule_simulation
from app.scheduling.rescheduling import ReschedulingEngine
from app.core.deps import get_current_user, require_planner
from app.models.user import User

router = APIRouter(prefix="/schedule", tags=["Schedule"])


@router.get("")
def list_schedules(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    schedules = db.query(Schedule).order_by(Schedule.created_at.desc()).limit(20).all()
    return [
        {
            "id": s.id,
            "algorithm": s.algorithm,
            "makespan": s.makespan,
            "total_tardiness": s.total_tardiness,
            "machine_utilization": s.machine_utilization,
            "status": s.status.value,
            "created_at": s.created_at.isoformat() if s.created_at else None,
            "entry_count": len(s.entries),
            "scenario_config": s.scenario_config,
        }
        for s in schedules
    ]


@router.get("/active")
def get_active_schedule(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    schedule = (
        db.query(Schedule)
        .filter(Schedule.status == ScheduleStatus.ACTIVE)
        .order_by(Schedule.created_at.desc())
        .first()
    )
    if not schedule:
        # Fallback to latest
        schedule = db.query(Schedule).order_by(Schedule.created_at.desc()).first()

    if not schedule:
        # Auto-run an initial FIFO schedule if none exists
        res = run_schedule_simulation("fifo", num_jobs=10, num_machines=5, seed=42, db_session=db)
        return {
            "id": res.get("schedule_id", 1),
            "algorithm": "fifo",
            "makespan": res["metrics"]["makespan"],
            "total_tardiness": res["metrics"]["total_tardiness"],
            "machine_utilization": res["metrics"]["machine_utilization"],
            "status": "active",
            "metrics": res["metrics"],
            "entries": res["entries"],
        }

    return {
        "id": schedule.id,
        "algorithm": schedule.algorithm,
        "makespan": schedule.makespan,
        "total_tardiness": schedule.total_tardiness,
        "machine_utilization": schedule.machine_utilization,
        "status": schedule.status.value,
        "created_at": schedule.created_at.isoformat() if schedule.created_at else None,
        "scenario_config": schedule.scenario_config,
        "entries": [
            {
                "id": e.id,
                "job_id": e.job_id,
                "operation_id": e.operation_id,
                "machine_id": e.machine_id,
                "start_time": e.start_time,
                "end_time": e.end_time,
                "processing_time": e.processing_time,
                "priority": e.priority,
                "status": e.status,
            }
            for e in schedule.entries
        ],
    }


@router.get("/{schedule_id}")
def get_schedule(schedule_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    schedule = db.query(Schedule).filter(Schedule.id == schedule_id).first()
    if not schedule:
        raise HTTPException(status_code=404, detail="Schedule not found")

    return {
        "id": schedule.id,
        "algorithm": schedule.algorithm,
        "makespan": schedule.makespan,
        "total_tardiness": schedule.total_tardiness,
        "machine_utilization": schedule.machine_utilization,
        "status": schedule.status.value,
        "created_at": schedule.created_at.isoformat() if schedule.created_at else None,
        "scenario_config": schedule.scenario_config,
        "entries": [
            {
                "id": e.id,
                "job_id": e.job_id,
                "operation_id": e.operation_id,
                "machine_id": e.machine_id,
                "start_time": e.start_time,
                "end_time": e.end_time,
                "processing_time": e.processing_time,
                "priority": e.priority,
                "status": e.status,
            }
            for e in schedule.entries
        ],
    }


@router.post("/generate")
def generate_schedule(
    algorithm: str = "fifo",
    num_jobs: int = 10,
    num_machines: int = 5,
    seed: int = 42,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_planner),
):
    try:
        res = run_schedule_simulation(
            algorithm=algorithm,
            num_jobs=num_jobs,
            num_machines=num_machines,
            seed=seed,
            db_session=db,
        )
        return res
    except Exception as ex:
        raise HTTPException(status_code=500, detail=f"Schedule generation failed: {str(ex)}")


@router.post("/reschedule")
def trigger_reschedule(
    disruption_type: str = "machine_breakdown",
    machine_id: str = "M01",
    repair_duration: float = 8.0,
    algorithm: str = "ppo_cvar",
    current_time: float = 15.0,
    num_jobs: int = 10,
    num_machines: int = 5,
    seed: int = 42,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_planner),
):
    # Fetch active schedule entries
    active_sched = (
        db.query(Schedule)
        .filter(Schedule.status == ScheduleStatus.ACTIVE)
        .order_by(Schedule.created_at.desc())
        .first()
    )
    entries = []
    if active_sched:
        entries = [
            {
                "job_id": e.job_id,
                "operation_id": e.operation_id,
                "machine_id": e.machine_id,
                "start_time": e.start_time,
                "end_time": e.end_time,
                "processing_time": e.processing_time,
                "priority": e.priority,
            }
            for e in active_sched.entries
        ]

    res = ReschedulingEngine.trigger_rescheduling(
        disruption_type=disruption_type,
        disruption_details={"machine_id": machine_id, "repair_duration": repair_duration},
        current_schedule_entries=entries,
        algorithm=algorithm,
        num_jobs=num_jobs,
        num_machines=num_machines,
        current_time=current_time,
        seed=seed,
        db_session=db,
    )
    return res
