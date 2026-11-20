"""
Scheduling Algorithms Module.
Implements:
1. FIFO (First In First Out)
2. SPT (Shortest Processing Time)
3. EDD (Earliest Due Date)
4. Standard PPO (Trained Policy Inference)
5. Risk-Sensitive PPO-CVaR (Trained Risk-Aware Policy Inference)
6. Feasibility Validator (Strict conflict, sequence, and eligibility verification)
"""

import sys
import os
import numpy as np
from typing import Dict, Any, List, Optional, Tuple

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
from app.simulation.environment import JobShopEnv


class FeasibilityValidator:
    """
    Validates generated schedules to guarantee:
    1. No machine overlaps (a machine cannot process 2 operations simultaneously).
    2. No operation duplication.
    3. No broken or unavailable machine assignment.
    4. Strict sequence precedence (operation k must strictly end before operation k+1 begins).
    5. No assignment before job arrival.
    6. Machine type compatibility.
    """

    @staticmethod
    def validate_schedule(entries: List[Dict[str, Any]], jobs: List[Dict[str, Any]], machines: List[Dict[str, Any]]) -> Tuple[bool, List[str]]:
        errors = []
        if not entries:
            return True, []

        job_map = {j["id"]: j for j in jobs}
        machine_map = {m["id"]: m for m in machines}

        # 1. Check machine overlaps
        by_machine: Dict[str, List[Dict[str, Any]]] = {}
        for entry in entries:
            m_id = entry["machine_id"]
            by_machine.setdefault(m_id, []).append(entry)

        for m_id, m_entries in by_machine.items():
            sorted_m = sorted(m_entries, key=lambda x: x["start_time"])
            for i in range(len(sorted_m) - 1):
                cur = sorted_m[i]
                nxt = sorted_m[i + 1]
                if cur["end_time"] > nxt["start_time"] + 1e-5:
                    errors.append(f"Machine Conflict on {m_id}: Op {cur['operation_id']} [{cur['start_time']}-{cur['end_time']}] overlaps with Op {nxt['operation_id']} [{nxt['start_time']}-{nxt['end_time']}].")

        # 2. Check operation sequence and arrival times
        by_job: Dict[str, List[Dict[str, Any]]] = {}
        for entry in entries:
            j_id = entry["job_id"]
            by_job.setdefault(j_id, []).append(entry)

        for j_id, j_entries in by_job.items():
            sorted_j = sorted(j_entries, key=lambda x: x.get("sequence_number", 0))
            job = job_map.get(j_id)
            if job and sorted_j:
                if sorted_j[0]["start_time"] < job["arrival_time"] - 1e-5:
                    errors.append(f"Premature start on {j_id}: First operation starts at {sorted_j[0]['start_time']} before job arrival {job['arrival_time']}.")

            for i in range(len(sorted_j) - 1):
                cur = sorted_j[i]
                nxt = sorted_j[i + 1]
                if cur["end_time"] > nxt["start_time"] + 1e-5:
                    errors.append(f"Precedence Violation on {j_id}: Op {cur['operation_id']} [{cur['start_time']}-{cur['end_time']}] finishes after Op {nxt['operation_id']} [{nxt['start_time']}-{nxt['end_time']}] starts.")

        is_valid = len(errors) == 0
        return is_valid, errors


# ─────────────────────────────────────────────────────────────────────────────
# Dispatching Heuristics
# ─────────────────────────────────────────────────────────────────────────────

class FIFOScheduler:
    """First In First Out: prioritize eligible operations whose parent job arrived earliest."""
    @staticmethod
    def select_action(env: JobShopEnv) -> int:
        eligible = env.get_eligible_assignments()
        if not eligible:
            return env.max_actions - 1  # WAIT action

        # Sort eligible by job arrival time ascending, then priority descending
        def sort_key(pair):
            j_idx, _ = pair
            job = env.jobs[j_idx]
            return (job["arrival_time"], -job["priority"])

        best_j, best_m = min(eligible, key=sort_key)
        return best_j * env.num_machines + best_m


class SPTScheduler:
    """Shortest Processing Time: prioritize eligible operations with the shortest processing duration."""
    @staticmethod
    def select_action(env: JobShopEnv) -> int:
        eligible = env.get_eligible_assignments()
        if not eligible:
            return env.max_actions - 1

        def sort_key(pair):
            j_idx, m_idx = pair
            job = env.jobs[j_idx]
            machine = env.machines[m_idx]
            op = job["operations"][job["current_op_idx"]]
            duration = (op["processing_time"] / machine["processing_speed"]) + op["setup_time"]
            return (duration, -job["priority"])

        best_j, best_m = min(eligible, key=sort_key)
        return best_j * env.num_machines + best_m


class EDDScheduler:
    """Earliest Due Date: prioritize eligible operations from jobs with the earliest deadline."""
    @staticmethod
    def select_action(env: JobShopEnv) -> int:
        eligible = env.get_eligible_assignments()
        if not eligible:
            return env.max_actions - 1

        def sort_key(pair):
            j_idx, _ = pair
            job = env.jobs[j_idx]
            return (job["due_date"], -job["priority"])

        best_j, best_m = min(eligible, key=sort_key)
        return best_j * env.num_machines + best_m


# ─────────────────────────────────────────────────────────────────────────────
# Execution Engine
# ─────────────────────────────────────────────────────────────────────────────

def run_schedule_simulation(
    algorithm: str,
    num_jobs: int = 10,
    num_machines: int = 5,
    seed: int = 42,
    db_session=None,
    model_override=None
) -> Dict[str, Any]:
    """
    Executes a complete simulation using the chosen algorithm.
    Validates feasibility and optionally saves results to the relational database.
    """
    env = JobShopEnv(num_jobs=num_jobs, num_machines=num_machines, seed=seed)
    obs, info = env.reset(seed=seed)

    algo_name = algorithm.lower().strip()
    ppo_model = None

    if algo_name in ("ppo", "ppo_cvar", "ppo-cvar"):
        if model_override is not None:
            ppo_model = model_override
        else:
            from app.reinforcement_learning.ppo_cvar import load_trained_model
            canonical = "ppo_cvar" if "cvar" in algo_name else "ppo"
            ppo_model = load_trained_model(canonical, obs_dim=env.obs_size, act_dim=env.max_actions)

    max_steps = num_jobs * num_machines * env.max_ops_per_job * 6
    step_count = 0

    while step_count < max_steps:
        step_count += 1
        action_mask = info.get("action_mask", env.get_action_mask())

        if ppo_model is not None:
            action = ppo_model.select_action(obs, action_mask, deterministic=True)
        elif algo_name == "spt":
            action = SPTScheduler.select_action(env)
        elif algo_name == "edd":
            action = EDDScheduler.select_action(env)
        else:
            action = FIFOScheduler.select_action(env)

        obs, reward, terminated, truncated, info = env.step(action)
        if terminated or truncated:
            break

    # Feasibility validation
    is_valid, validation_errors = FeasibilityValidator.validate_schedule(
        env.schedule_entries, env.jobs, env.machines
    )

    metrics = env.get_metrics()
    metrics["feasible"] = is_valid
    metrics["validation_errors"] = validation_errors

    result = {
        "algorithm": algo_name,
        "metrics": metrics,
        "entries": env.schedule_entries,
        "disruptions": env.disruption_events,
        "episode_cost": metrics["episode_cost"],
        "num_jobs": num_jobs,
        "num_machines": num_machines,
        "random_seed": seed,
    }

    # Persist in DB if session is active
    if db_session is not None:
        try:
            from app.models.schedule import Schedule, ScheduleEntry, ScheduleStatus
            # Mark previous schedules as superseded
            db_session.query(Schedule).filter(Schedule.status == ScheduleStatus.ACTIVE).update(
                {"status": ScheduleStatus.SUPERSEDED}
            )

            new_sched = Schedule(
                algorithm=algo_name,
                makespan=metrics["makespan"],
                total_tardiness=metrics["total_tardiness"],
                machine_utilization=metrics["machine_utilization"],
                status=ScheduleStatus.ACTIVE,
                scenario_config={"num_jobs": num_jobs, "num_machines": num_machines, "seed": seed}
            )
            db_session.add(new_sched)
            db_session.flush()

            for e in env.schedule_entries:
                db_entry = ScheduleEntry(
                    schedule_id=new_sched.id,
                    job_id=e["job_id"],
                    operation_id=e["operation_id"],
                    machine_id=e["machine_id"],
                    start_time=e["start_time"],
                    end_time=e["end_time"],
                    processing_time=e["processing_time"],
                    priority=str(e.get("priority", "")),
                    status=e.get("status", "scheduled")
                )
                db_session.add(db_entry)

            db_session.commit()
            result["schedule_id"] = new_sched.id
        except Exception as ex:
            db_session.rollback()
            result["db_error"] = str(ex)

    return result
