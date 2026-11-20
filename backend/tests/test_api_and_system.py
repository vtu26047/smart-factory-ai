"""
End-to-End System Tests for SMART FACTORY AI.
Tests:
- Authentication & JWT generation
- Job and Operation precedence
- Machine capabilities and conflict prevention
- Feasibility validation (No overlap, sequential ordering)
- Dispatch heuristics (FIFO, SPT, EDD)
- Dynamic rescheduling under machine breakdown
"""

import pytest
import numpy as np
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from app.core.security import get_password_hash, verify_password, create_access_token, decode_token
from app.simulation.environment import JobShopEnv
from app.scheduling.algorithms import (
    FeasibilityValidator,
    FIFOScheduler,
    SPTScheduler,
    EDDScheduler,
    run_schedule_simulation,
)
from app.scheduling.rescheduling import ReschedulingEngine


class TestAuthAndSecurity:
    def test_password_hashing_and_verification(self):
        password = "superSecretPassword123!"
        hashed = get_password_hash(password)
        assert verify_password(password, hashed) is True
        assert verify_password("wrongPassword", hashed) is False

    def test_jwt_token_creation_and_decoding(self):
        payload = {"sub": "planner_user", "role": "planner"}
        token = create_access_token(payload)
        decoded = decode_token(token)
        assert decoded is not None
        assert decoded.get("sub") == "planner_user"
        assert decoded.get("role") == "planner"


class TestSimulationAndPrecedence:
    def test_env_initialization_and_precedence(self):
        env = JobShopEnv(num_jobs=6, num_machines=3, seed=100)
        obs, info = env.reset(seed=100)
        assert obs.shape[0] == env.obs_size
        assert info["total_jobs"] == 6

        # Step through with FIFO
        done = False
        steps = 0
        while not done and steps < 500:
            action = FIFOScheduler.select_action(env)
            obs, reward, terminated, truncated, info = env.step(action)
            done = terminated or truncated
            steps += 1

        metrics = env.get_metrics()
        assert metrics["completed_jobs"] == 6
        assert metrics["makespan"] > 0.0

        # Validate schedule feasibility
        is_valid, errors = FeasibilityValidator.validate_schedule(
            env.schedule_entries, env.jobs, env.machines
        )
        assert is_valid is True, f"Validation errors found: {errors}"


class TestReschedulingEngine:
    def test_dynamic_breakdown_rescheduling(self):
        # 1. Generate baseline
        baseline = run_schedule_simulation("fifo", num_jobs=6, num_machines=3, seed=42)
        assert baseline["metrics"]["feasible"] is True

        # 2. Trigger dynamic rescheduling under breakdown
        resched = ReschedulingEngine.trigger_rescheduling(
            disruption_type="machine_breakdown",
            disruption_details={"machine_id": "M01", "repair_duration": 10.0},
            current_schedule_entries=baseline["entries"],
            algorithm="spt",
            current_time=15.0,
            num_jobs=6,
            num_machines=3,
            seed=42,
        )

        assert resched["rescheduled"] is True
        assert resched["new_makespan"] >= 0.0
        assert resched["computation_time_ms"] >= 0.0
        assert "frozen_operations_count" in resched
