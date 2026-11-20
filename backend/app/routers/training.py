from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Optional, Dict, Any
from app.database.base import get_db
from app.models.training import TrainingRun, TrainedModel, TrainingStatus
from app.reinforcement_learning.trainer import start_training_run, stop_training_run
from app.core.deps import get_current_user, require_admin
from app.models.user import User

router = APIRouter(prefix="/train", tags=["Training"])


@router.post("/ppo")
def trigger_ppo_training(
    total_timesteps: int = 15000,
    learning_rate: float = 3e-4,
    batch_size: int = 64,
    n_epochs: int = 5,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    config = {
        "total_timesteps": total_timesteps,
        "learning_rate": learning_rate,
        "batch_size": batch_size,
        "n_epochs": n_epochs,
        "beta": 0.90,
        "lambda": 0.0,
    }
    run = TrainingRun(
        algorithm="ppo",
        status=TrainingStatus.PENDING,
        config=config,
        total_timesteps=total_timesteps,
    )
    db.add(run)
    db.commit()
    db.refresh(run)

    start_training_run(run.id, "ppo", config)
    return {"run_id": run.id, "algorithm": "ppo", "status": "started", "config": config}


@router.post("/cvar")
def trigger_cvar_training(
    total_timesteps: int = 15000,
    learning_rate: float = 3e-4,
    batch_size: int = 64,
    n_epochs: int = 5,
    beta: float = 0.90,
    lam: float = 0.50,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    config = {
        "total_timesteps": total_timesteps,
        "learning_rate": learning_rate,
        "batch_size": batch_size,
        "n_epochs": n_epochs,
        "beta": beta,
        "lambda": lam,
    }
    run = TrainingRun(
        algorithm="ppo_cvar",
        status=TrainingStatus.PENDING,
        config=config,
        total_timesteps=total_timesteps,
    )
    db.add(run)
    db.commit()
    db.refresh(run)

    start_training_run(run.id, "ppo_cvar", config)
    return {"run_id": run.id, "algorithm": "ppo_cvar", "status": "started", "config": config}


@router.get("/status/{run_id}")
def get_training_status(run_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    run = db.query(TrainingRun).filter(TrainingRun.id == run_id).first()
    if not run:
        raise HTTPException(status_code=404, detail="Training run not found")

    return {
        "id": run.id,
        "algorithm": run.algorithm,
        "status": run.status.value,
        "current_timesteps": run.current_timesteps,
        "total_timesteps": run.total_timesteps,
        "num_episodes": run.num_episodes,
        "mean_reward": run.mean_reward,
        "mean_cost": run.mean_cost,
        "cvar_cost": run.cvar_cost,
        "training_duration": run.training_duration,
        "reward_history": run.reward_history or [],
        "cost_history": run.cost_history or [],
        "cvar_history": run.cvar_history or [],
        "error_message": run.error_message,
        "created_at": run.created_at.isoformat() if run.created_at else None,
        "completed_at": run.completed_at.isoformat() if run.completed_at else None,
    }


@router.post("/stop/{run_id}")
def stop_run(run_id: int, db: Session = Depends(get_db), current_user: User = Depends(require_admin)):
    success = stop_training_run(run_id)
    return {"run_id": run_id, "stopped": success}


@router.get("/history")
def get_training_history(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    runs = db.query(TrainingRun).order_by(TrainingRun.created_at.desc()).limit(20).all()
    return [
        {
            "id": r.id,
            "algorithm": r.algorithm,
            "status": r.status.value,
            "current_timesteps": r.current_timesteps,
            "total_timesteps": r.total_timesteps,
            "num_episodes": r.num_episodes,
            "mean_reward": r.mean_reward,
            "mean_cost": r.mean_cost,
            "cvar_cost": r.cvar_cost,
            "training_duration": r.training_duration,
            "created_at": r.created_at.isoformat() if r.created_at else None,
        }
        for r in runs
    ]


@router.get("/models")
def list_models(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    models = db.query(TrainedModel).order_by(TrainedModel.created_at.desc()).all()
    return [
        {
            "id": m.id,
            "algorithm": m.algorithm,
            "version": m.version,
            "is_active": m.is_active,
            "timesteps_trained": m.timesteps_trained,
            "mean_reward": m.mean_reward,
            "created_at": m.created_at.isoformat() if m.created_at else None,
        }
        for m in models
    ]
