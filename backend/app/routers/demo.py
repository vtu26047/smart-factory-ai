from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database.base import get_db
from app.utils.demo_data import seed_demo_data, reset_demo_factory
from app.scheduling.algorithms import run_schedule_simulation
from app.scheduling.rescheduling import ReschedulingEngine
from app.core.deps import require_admin
from app.models.user import User

router = APIRouter(prefix="/demo", tags=["Demo"])


@router.post("/load")
def load_demo(db: Session = Depends(get_db)):
    result = seed_demo_data(db)
    # Also generate initial schedule so the Gantt chart and dashboard immediately have live content
    run_schedule_simulation("fifo", num_jobs=10, num_machines=5, seed=42, db_session=db)
    return result


@router.post("/reset")
def reset_demo(db: Session = Depends(get_db)):
    result = reset_demo_factory(db)
    run_schedule_simulation("fifo", num_jobs=10, num_machines=5, seed=42, db_session=db)
    return result


@router.post("/scenario/disruption-workflow")
def run_interactive_demo_scenario(db: Session = Depends(get_db)):
    """
    Executes the End-to-End Demo Scenario:
    1. Factory starts processing baseline schedule.
    2. A critical machine (M01) suffers an unplanned breakdown.
    3. An urgent rush order arrives simultaneously.
    4. Multi-agent coordinator detects changes and triggers rolling-horizon rescheduling.
    5. Revised schedule is produced using PPO-CVaR.
    6. Performance delta (makespan, tardiness) is computed.
    """
    # 1. Baseline schedule
    baseline = run_schedule_simulation("fifo", num_jobs=10, num_machines=5, seed=42, db_session=db)

    # 2. Trigger dynamic rescheduling under breakdown & urgent job
    resched = ReschedulingEngine.trigger_rescheduling(
        disruption_type="machine_breakdown",
        disruption_details={"machine_id": "M01", "repair_duration": 10.0},
        current_schedule_entries=baseline["entries"],
        algorithm="ppo_cvar",
        current_time=12.0,
        num_jobs=11,
        num_machines=5,
        seed=43,
        db_session=db,
    )

    return {
        "status": "success",
        "scenario_title": "Multi-Disruption Dynamic Rescheduling Workflow",
        "baseline_makespan": baseline["metrics"]["makespan"],
        "baseline_tardiness": baseline["metrics"]["total_tardiness"],
        "rescheduled_makespan": resched["new_makespan"],
        "rescheduled_tardiness": resched["new_metrics"]["total_tardiness"],
        "delta_makespan": resched["delta_makespan"],
        "computation_time_ms": resched["computation_time_ms"],
        "affected_machines": resched["affected_machines"],
        "affected_jobs": resched["affected_jobs"],
        "revised_entries": resched["entries"],
    }
