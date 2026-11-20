"""
Tests for VaR, CVaR, Episode Weighting, and Lambda=0 equivalence.
"""

import pytest
import numpy as np
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from app.reinforcement_learning.ppo_cvar import (
    calculate_var_cvar,
    compute_episode_weights,
    PPOTrainer,
    ActorCritic,
)
from app.simulation.environment import JobShopEnv


def test_var_cvar_basic():
    # In costs 10 to 100, 90th percentile is ~91
    costs = [float(x) for x in range(10, 101, 10)]
    var, cvar = calculate_var_cvar(costs, beta=0.90)
    assert cvar >= var, f"CVaR ({cvar}) must be >= VaR ({var})"
    assert var > 80.0


def test_cvar_monotonicity():
    costs = [10.0, 20.0, 30.0, 40.0, 50.0, 60.0, 70.0, 80.0, 90.0, 100.0]
    var_80, cvar_80 = calculate_var_cvar(costs, beta=0.80)
    var_90, cvar_90 = calculate_var_cvar(costs, beta=0.90)
    assert cvar_90 >= cvar_80, "Higher confidence beta must yield non-decreasing CVaR"


def test_lambda_zero_reduces_to_standard_ppo():
    """
    Theoretical requirement:
    When lambda = 0, omega_n = (1 - 0) + 0 / (1 - beta) * I = 1.0 for all n.
    All weights must be identical and normalized to 1.
    """
    costs = [15.0, 30.0, 120.0, 45.0, 200.0, 80.0, 10.0, 95.0]
    weights = compute_episode_weights(costs, beta=0.90, lam=0.0)
    assert len(weights) == len(costs)
    np.testing.assert_allclose(weights, np.ones(len(costs), dtype=np.float32), rtol=1e-5)


def test_tail_weighting_favors_worst_episodes():
    costs = [10.0, 12.0, 15.0, 20.0, 25.0, 30.0, 35.0, 40.0, 90.0, 100.0]
    weights = compute_episode_weights(costs, beta=0.80, lam=0.50)
    # The two worst episodes (90, 100) must have significantly higher weights than low-cost episodes
    assert weights[-1] > weights[0]
    assert weights[-2] > weights[0]


def test_ppo_single_training_step():
    env = JobShopEnv(num_jobs=4, num_machines=2, seed=42)
    trainer = PPOTrainer(env=env, beta=0.90, lam=0.50)
    rollout = trainer.collect_rollout(num_episodes=2)
    assert "episodes" in rollout
    assert len(rollout["episodes"]) == 2
    metrics = trainer.train_step(rollout)
    assert "policy_loss" in metrics
    assert "value_loss" in metrics
    assert "cvar" in metrics
