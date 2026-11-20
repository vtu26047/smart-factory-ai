"""
Background Training Orchestrator.
Manages non-blocking async execution of PPO and PPO-CVaR training runs,
tracking progress, metrics, and persistence to database and disk.
"""

import os
import sys
import time
import logging
import threading
from typing import Dict, Any, Optional

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from app.database.base import SessionLocal
from app.models.training import TrainingRun, TrainedModel, TrainingStatus
from app.simulation.environment import JobShopEnv
from app.reinforcement_learning.ppo_cvar import PPOTrainer, save_trained_model

logger = logging.getLogger(__name__)

# Active background training worker registry
_active_trainers: Dict[int, Dict[str, Any]] = {}


def start_training_run(run_id: int, algorithm: str, config: Dict[str, Any]):
    """Spawns an asynchronous background thread for the training run."""
    def worker():
        db = SessionLocal()
        try:
            run_record = db.query(TrainingRun).filter(TrainingRun.id == run_id).first()
            if not run_record:
                return

            run_record.status = TrainingStatus.RUNNING
            db.commit()

            total_timesteps = int(config.get("total_timesteps", 10000))
            learning_rate = float(config.get("learning_rate", 3e-4))
            batch_size = int(config.get("batch_size", 64))
            n_epochs = int(config.get("n_epochs", 5))
            beta = float(config.get("beta", 0.90))
            lam = float(config.get("lambda", 0.50)) if "cvar" in algorithm.lower() else 0.0

            env = JobShopEnv(num_jobs=8, num_machines=4, seed=42)
            trainer = PPOTrainer(
                env=env,
                learning_rate=learning_rate,
                batch_size=batch_size,
                n_epochs=n_epochs,
                beta=beta,
                lam=lam,
            )

            _active_trainers[run_id] = {"stop_flag": False, "trainer": trainer}

            reward_hist = []
            cost_hist = []
            cvar_hist = []
            timesteps_done = 0
            episodes_per_batch = 6
            start_time = time.time()

            while timesteps_done < total_timesteps:
                if _active_trainers[run_id]["stop_flag"]:
                    run_record.status = TrainingStatus.CANCELLED
                    db.commit()
                    return

                rollout = trainer.collect_rollout(num_episodes=episodes_per_batch)
                metrics = trainer.train_step(rollout)

                step_increment = sum(len(ep["obs"]) for ep in rollout["episodes"])
                timesteps_done += step_increment

                reward_hist.append(rollout["mean_reward"])
                cost_hist.append(rollout["mean_cost"])
                cvar_hist.append(rollout["cvar"])

                # Update DB record periodically
                run_record.current_timesteps = timesteps_done
                run_record.num_episodes = len(reward_hist) * episodes_per_batch
                run_record.mean_reward = round(rollout["mean_reward"], 2)
                run_record.mean_cost = round(rollout["mean_cost"], 2)
                run_record.cvar_cost = round(rollout["cvar"], 2)
                run_record.reward_history = reward_hist[-100:]
                run_record.cost_history = cost_hist[-100:]
                run_record.cvar_history = cvar_hist[-100:]
                run_record.training_duration = round(time.time() - start_time, 2)
                db.commit()

            # Save the trained model checkpoint
            model_path = save_trained_model(
                trainer.model,
                algorithm=algorithm.lower(),
                metadata={
                    "run_id": run_id,
                    "timesteps": timesteps_done,
                    "final_reward": round(reward_hist[-1], 2) if reward_hist else 0.0,
                    "final_cvar": round(cvar_hist[-1], 2) if cvar_hist else 0.0,
                    "config": config,
                }
            )

            # Record model in trained_models table
            db.query(TrainedModel).filter(TrainedModel.algorithm == algorithm.lower()).update({"is_active": False})
            model_record = TrainedModel(
                training_run_id=run_id,
                algorithm=algorithm.lower(),
                version=time.strftime("%Y%m%d_%H%M%S"),
                model_path=model_path,
                is_active=True,
                timesteps_trained=timesteps_done,
                mean_reward=round(reward_hist[-1], 2) if reward_hist else 0.0,
            )
            db.add(model_record)

            run_record.status = TrainingStatus.COMPLETED
            run_record.completed_at = time.strftime("%Y-%m-%d %H:%M:%S")
            db.commit()

        except Exception as ex:
            logger.exception("Training error: %s", ex)
            try:
                run_record = db.query(TrainingRun).filter(TrainingRun.id == run_id).first()
                if run_record:
                    run_record.status = TrainingStatus.FAILED
                    run_record.error_message = str(ex)
                    db.commit()
            except Exception:
                pass
        finally:
            _active_trainers.pop(run_id, None)
            db.close()

    t = threading.Thread(target=worker, daemon=True)
    t.start()


def stop_training_run(run_id: int) -> bool:
    if run_id in _active_trainers:
        _active_trainers[run_id]["stop_flag"] = True
        return True
    return False
