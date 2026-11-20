from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session
from app.database.base import get_db
from app.models.experiment import AlgorithmComparison
from app.experiments.runner import run_benchmark_experiment, export_experiment_csv
from app.core.deps import get_current_user, require_planner
from app.models.user import User
import threading
import time

router = APIRouter(prefix="/experiments", tags=["Experiments"])


@router.post("/run")
def trigger_experiment_run(
    num_scenarios: int = 5,
    seed: int = 42,
    num_jobs: int = 10,
    num_machines: int = 5,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_planner),
):
    exp_name = f"Benchmark_{time.strftime('%Y%m%d_%H%M%S')}"
    exp = AlgorithmComparison(
        experiment_name=exp_name,
        num_scenarios=num_scenarios,
        random_seed=seed,
        scenario_config={"num_jobs": num_jobs, "num_machines": num_machines},
        status="pending",
    )
    db.add(exp)
    db.commit()
    db.refresh(exp)

    def worker():
        run_benchmark_experiment(
            exp_id=exp.id,
            num_scenarios=num_scenarios,
            seed=seed,
            num_jobs=num_jobs,
            num_machines=num_machines,
        )

    t = threading.Thread(target=worker, daemon=True)
    t.start()

    return {"experiment_id": exp.id, "name": exp_name, "status": "running", "num_scenarios": num_scenarios}


@router.get("")
def list_experiments(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    exps = db.query(AlgorithmComparison).order_by(AlgorithmComparison.created_at.desc()).limit(20).all()
    return [
        {
            "id": e.id,
            "name": e.experiment_name,
            "status": e.status,
            "num_scenarios": e.num_scenarios,
            "random_seed": e.random_seed,
            "scenario_config": e.scenario_config,
            "summary": e.summary,
            "created_at": e.created_at.isoformat() if e.created_at else None,
            "completed_at": e.completed_at.isoformat() if e.completed_at else None,
        }
        for e in exps
    ]


@router.get("/{exp_id}")
def get_experiment_detail(exp_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    exp = db.query(AlgorithmComparison).filter(AlgorithmComparison.id == exp_id).first()
    if not exp:
        raise HTTPException(status_code=404, detail="Experiment not found")

    return {
        "id": exp.id,
        "name": exp.experiment_name,
        "status": exp.status,
        "num_scenarios": exp.num_scenarios,
        "random_seed": exp.random_seed,
        "scenario_config": exp.scenario_config,
        "summary": exp.summary,
        "results": exp.results,
        "created_at": exp.created_at.isoformat() if exp.created_at else None,
        "completed_at": exp.completed_at.isoformat() if exp.completed_at else None,
    }


@router.get("/{exp_id}/export/csv")
def download_experiment_csv(exp_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    exp = db.query(AlgorithmComparison).filter(AlgorithmComparison.id == exp_id).first()
    if not exp or not exp.summary:
        raise HTTPException(status_code=404, detail="Experiment summary not available")

    csv_data = export_experiment_csv(exp.summary)
    return Response(
        content=csv_data,
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename=benchmark_experiment_{exp_id}.csv"},
    )
