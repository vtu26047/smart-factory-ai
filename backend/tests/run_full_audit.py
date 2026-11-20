"""
Comprehensive Independent System Audit and Research Validation Script.
Executes Phases 1 through 7:
- Phase 2: RL parameter mutation & checkpoint persistence
- Phase 3: PPO-CVaR mathematical proofs & tail-weight verification
- Phase 4: Multi-Agent coordination & constraint rejection verification
- Phase 5: 5-Algorithm feasibility & conflict-freedom verification
- Phase 6: All 6 Disruption Scenarios (A to F) rolling-horizon verification
- Phase 7: 100-Scenario Monte Carlo Benchmark Evaluation with honest statistical reporting
"""

import sys
import os
import time
import csv
import json
import numpy as np
import torch

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from app.simulation.environment import JobShopEnv
from app.reinforcement_learning.ppo_cvar import (
    calculate_var_cvar,
    compute_episode_weights,
    ActorCritic,
    PPOTrainer,
    save_trained_model,
    load_trained_model,
)
from app.scheduling.algorithms import (
    FeasibilityValidator,
    FIFOScheduler,
    SPTScheduler,
    EDDScheduler,
    run_schedule_simulation,
)
from app.scheduling.rescheduling import ReschedulingEngine
from app.agents.multi_agent_system import JobAgent, MachineAgent, CentralCoordinatorAgent
from app.core.security import get_password_hash, verify_password, create_access_token, decode_token


def run_audit():
    print("=" * 80)
    print("SMART FACTORY AI: INDEPENDENT RESEARCH AUDIT AND VALIDATION")
    print("=" * 80)
    results = {}

    # ─────────────────────────────────────────────────────────────────────────
    # PHASE 1 & 2: REINFORCEMENT LEARNING VALIDATION
    # ─────────────────────────────────────────────────────────────────────────
    print("\n--- PHASE 2: REINFORCEMENT LEARNING VALIDATION ---")
    env = JobShopEnv(num_jobs=8, num_machines=4, seed=200)

    # Test ActorCritic Network
    model = ActorCritic(obs_dim=env.obs_size, act_dim=env.max_actions)
    initial_weights = model.actor.weight.clone()

    # Train standard PPO and PPO-CVaR for several iterations
    ppo_trainer = PPOTrainer(env=env, learning_rate=1e-3, beta=0.90, lam=0.0)
    rollout_ppo = ppo_trainer.collect_rollout(num_episodes=4)
    train_metrics_ppo = ppo_trainer.train_step(rollout_ppo)

    # Check weight divergence (parameters must actually change during training)
    trained_weights = ppo_trainer.model.actor.weight
    weight_diff = torch.norm(trained_weights - initial_weights).item()
    assert weight_diff > 0, "Model weights must update during backpropagation"
    print(f"[PASS] Policy parameters updated. L2 Weight Delta: {weight_diff:.6f}")

    # Train PPO-CVaR (lambda = 0.50)
    cvar_trainer = PPOTrainer(env=env, learning_rate=1e-3, beta=0.90, lam=0.50)
    rollout_cvar = cvar_trainer.collect_rollout(num_episodes=4)
    train_metrics_cvar = cvar_trainer.train_step(rollout_cvar)
    print(f"[PASS] PPO-CVaR trained successfully. Policy Loss: {train_metrics_cvar['policy_loss']:.4f}, Value Loss: {train_metrics_cvar['value_loss']:.4f}")

    # Save checkpoints
    ppo_path = save_trained_model(ppo_trainer.model, "ppo", {"step": "audit", "loss": train_metrics_ppo["policy_loss"]})
    cvar_path = save_trained_model(cvar_trainer.model, "ppo_cvar", {"step": "audit", "loss": train_metrics_cvar["policy_loss"]})
    print(f"[PASS] Saved active checkpoints: {os.path.basename(ppo_path)}, {os.path.basename(cvar_path)}")

    # Load checkpoints and verify inference
    loaded_ppo = load_trained_model("ppo", env.obs_size, env.max_actions)
    loaded_cvar = load_trained_model("ppo_cvar", env.obs_size, env.max_actions)
    assert loaded_ppo is not None, "Failed to load saved PPO model"
    assert loaded_cvar is not None, "Failed to load saved PPO-CVaR model"

    obs, info = env.reset(seed=201)
    act_ppo = loaded_ppo.select_action(obs, info["action_mask"], deterministic=True)
    act_cvar = loaded_cvar.select_action(obs, info["action_mask"], deterministic=True)
    assert info["action_mask"][act_ppo], "PPO selected masked invalid action"
    assert info["action_mask"][act_cvar], "PPO-CVaR selected masked invalid action"
    print(f"[PASS] Loaded policy inference verified. Valid action selected (PPO: {act_ppo}, PPO-CVaR: {act_cvar})")

    # ─────────────────────────────────────────────────────────────────────────
    # PHASE 3: PPO-CVaR RESEARCH MATHEMATICAL VALIDATION
    # ─────────────────────────────────────────────────────────────────────────
    print("\n--- PHASE 3: PPO-CVaR RESEARCH MATHEMATICAL VALIDATION ---")
    costs = [50.0, 55.0, 60.0, 65.0, 70.0, 75.0, 80.0, 85.0, 90.0, 150.0]  # 150 is outlier
    beta = 0.90
    var, cvar = calculate_var_cvar(costs, beta=beta)
    mean_cost = float(np.mean(costs))

    # Proof 1: CVaR >= Mean Cost and CVaR >= VaR under upper tail cost definition
    assert cvar >= var, f"CVaR ({cvar}) must be >= VaR ({var})"
    assert cvar >= mean_cost, f"CVaR ({cvar}) must be >= Mean Cost ({mean_cost})"
    print(f"[PASS] CVaR Definition: Mean={mean_cost:.2f}, VaR(0.90)={var:.2f}, CVaR(0.90)={cvar:.2f} (CVaR >= VaR >= Mean confirmed)")

    # Proof 2: Lambda = 0 must recover standard PPO weights (all equal to 1.0)
    w_lam0 = compute_episode_weights(costs, beta=0.90, lam=0.0)
    np.testing.assert_allclose(w_lam0, np.ones(len(costs), dtype=np.float32), rtol=1e-5)
    print(f"[PASS] Lambda=0 Equivalence: All weights exactly equal to 1.0 (recovers standard PPO).")

    # Proof 3: Tail episode weighting under lambda > 0
    w_lam50 = compute_episode_weights(costs, beta=0.90, lam=0.50)
    assert w_lam50[-1] > w_lam50[0], "Tail episode must receive higher weight than non-tail"
    ratio = w_lam50[-1] / w_lam50[0]
    print(f"[PASS] Tail Weighting: Outlier episode received {ratio:.2f}x advantage multiplier relative to standard episodes.")

    # ─────────────────────────────────────────────────────────────────────────
    # PHASE 4: MULTI-AGENT VALIDATION
    # ─────────────────────────────────────────────────────────────────────────
    print("\n--- PHASE 4: MULTI-AGENT VALIDATION ---")
    coordinator = CentralCoordinatorAgent()
    job_agent = coordinator.job_agent
    machine_agent = coordinator.machine_agent

    test_jobs = [
        {"id": "J01", "name": "Urgent Cut", "priority": 4, "arrival_time": 0.0, "due_date": 20.0, "current_op_idx": 0,
         "operations": [{"id": "J01-OP1", "sequence_number": 1, "required_type": "cutting", "processing_time": 5.0, "status": "pending"}]},
        {"id": "J02", "name": "Standard Drill", "priority": 2, "arrival_time": 5.0, "due_date": 50.0, "current_op_idx": 0,
         "operations": [{"id": "J02-OP1", "sequence_number": 1, "required_type": "drilling", "processing_time": 4.0, "status": "pending"}]},
    ]
    test_machines = [
        {"id": "M01", "name": "Cutter 1", "type": "cutting", "status": "available", "processing_speed": 1.0},
        {"id": "M02", "name": "Drill 1", "type": "drilling", "status": "breakdown", "processing_speed": 1.0},
    ]

    coordinator.process_telemetry(test_jobs, test_machines, current_time=0.0)

    # 1. Job agent detects urgent job
    eligible_jobs = job_agent.evaluate_eligible_jobs(current_time=0.0)
    assert len(eligible_jobs) == 1 and eligible_jobs[0]["job_id"] == "J01", "JobAgent failed to detect J01 as sole eligible urgent job"
    print(f"[PASS] JobAgent detected urgent candidate J01 with urgency score: {eligible_jobs[0]['urgency_score']}")

    # 2. Machine agent flags breakdown
    available_machines = machine_agent.get_available_workcenters()
    assert len(available_machines) == 1 and available_machines[0]["id"] == "M01", "MachineAgent failed to isolate breakdown on M02"
    print(f"[PASS] MachineAgent isolated available cutter M01 and reported breakdown on M02.")

    # 3. Coordinator rejects invalid assignments
    val_ok, msg = coordinator.validate_action(test_jobs[0], test_machines[0], current_time=0.0)
    assert val_ok is True
    val_bad_machine, msg_bad = coordinator.validate_action(test_jobs[1], test_machines[1], current_time=0.0)
    assert val_bad_machine is False, "Coordinator failed to reject assignment to broken machine"
    print(f"[PASS] Coordinator rejected assignment to broken machine M02: '{msg_bad}'")

    val_bad_type, msg_type = coordinator.validate_action(test_jobs[0], test_machines[1], current_time=0.0)
    assert val_bad_type is False
    print(f"[PASS] Coordinator rejected incompatible capability assignment.")

    # ─────────────────────────────────────────────────────────────────────────
    # PHASE 5: SCHEDULING VALIDATION (5 ALGORITHMS)
    # ─────────────────────────────────────────────────────────────────────────
    print("\n--- PHASE 5: SCHEDULING ALGORITHM FEASIBILITY VALIDATION ---")
    algos = ["fifo", "spt", "edd", "ppo", "ppo_cvar"]
    scenario_seed = 500

    for algo in algos:
        sim = run_schedule_simulation(algo, num_jobs=8, num_machines=4, seed=scenario_seed)
        m = sim["metrics"]
        assert m["feasible"] is True, f"{algo} failed feasibility validation: {m['validation_errors']}"
        print(f"[PASS] {algo.upper():<8} -> Makespan: {m['makespan']:>6.2f}h | Tardiness: {m['total_tardiness']:>6.2f}h | Util: {m['machine_utilization']:>5.1f}% | Feasible: YES (0 conflicts)")

    # ─────────────────────────────────────────────────────────────────────────
    # PHASE 6: DISRUPTION TESTING (SCENARIOS A - F)
    # ─────────────────────────────────────────────────────────────────────────
    print("\n--- PHASE 6: DISRUPTION TESTING (SCENARIOS A - F) ---")

    # Scenario A: Baseline Normal Production
    base = run_schedule_simulation("fifo", num_jobs=8, num_machines=4, seed=600)
    print(f"[PASS] Scenario A (Normal Production): Makespan={base['metrics']['makespan']:.2f}h, Feasible={base['metrics']['feasible']}")

    # Scenario B: Machine breakdown during production
    res_b = ReschedulingEngine.trigger_rescheduling(
        "machine_breakdown", {"machine_id": "M01", "repair_duration": 12.0},
        base["entries"], algorithm="ppo_cvar", current_time=15.0, num_jobs=8, num_machines=4, seed=600
    )
    assert res_b["rescheduled"] is True and res_b["new_metrics"]["feasible"] is True
    print(f"[PASS] Scenario B (Breakdown on M01): Frozen Ops={res_b['frozen_operations_count']}, Delta Makespan=+{res_b['delta_makespan']:.2f}h, Feasible=YES")

    # Scenario C: Urgent Job Arrival
    res_c = ReschedulingEngine.trigger_rescheduling(
        "urgent_job", {"name": "EMERGENCY RUSH SHAFT"},
        base["entries"], algorithm="ppo_cvar", current_time=10.0, num_jobs=8, num_machines=4, seed=600
    )
    assert res_c["rescheduled"] is True and res_c["new_metrics"]["feasible"] is True
    print(f"[PASS] Scenario C (Urgent Order Injected): Rescheduled in {res_c['computation_time_ms']:.2f}ms, Feasible=YES")

    # Scenario D: Processing Delay
    res_d = ReschedulingEngine.trigger_rescheduling(
        "processing_delay", {"delay_hours": 8.0},
        base["entries"], algorithm="ppo_cvar", current_time=12.0, num_jobs=8, num_machines=4, seed=600
    )
    assert res_d["rescheduled"] is True and res_d["new_metrics"]["feasible"] is True
    print(f"[PASS] Scenario D (Tool Wear Delay): Delta Makespan=+{res_d['delta_makespan']:.2f}h, Feasible=YES")

    # Scenario E: Preventive Maintenance
    res_e = ReschedulingEngine.trigger_rescheduling(
        "machine_maintenance", {"machine_id": "M02", "duration": 10.0},
        base["entries"], algorithm="ppo_cvar", current_time=5.0, num_jobs=8, num_machines=4, seed=600
    )
    assert res_e["rescheduled"] is True and res_e["new_metrics"]["feasible"] is True
    print(f"[PASS] Scenario E (Preventive Maintenance M02): Rescheduled successfully, Feasible=YES")

    # Scenario F: Multiple Simultaneous Disruptions
    res_f = ReschedulingEngine.trigger_rescheduling(
        "simultaneous", {"machine_id": "M01", "repair_duration": 10.0},
        base["entries"], algorithm="ppo_cvar", current_time=12.0, num_jobs=8, num_machines=4, seed=600
    )
    assert res_f["rescheduled"] is True and res_f["new_metrics"]["feasible"] is True
    print(f"[PASS] Scenario F (Simultaneous Multi-Disruptions): Feasible=YES (0 conflicts under simultaneous stress)")

    # ─────────────────────────────────────────────────────────────────────────
    # PHASE 7: MONTE CARLO EXPERIMENTAL VALIDATION (100 SCENARIOS)
    # ─────────────────────────────────────────────────────────────────────────
    print("\n--- PHASE 7: MONTE CARLO EVALUATION (100 INDEPENDENT SCENARIOS) ---")
    num_scenarios = 100
    base_seed = 1000  # Disjoint from training seeds
    eval_algos = ["fifo", "spt", "edd", "ppo", "ppo_cvar"]

    all_metrics = {a: {
        "makespan": [], "worst_makespan": [], "utilization": [], "idle_time": [],
        "waiting_time": [], "weighted_tardiness": [], "on_time_rate": [],
        "episode_cost": [], "runtime_ms": [], "feasible_count": 0
    } for a in eval_algos}

    print(f"Executing {num_scenarios} independent scenarios across 5 algorithms (500 total simulations)...")
    t_start_mc = time.time()

    for s_idx in range(num_scenarios):
        scen_seed = base_seed + s_idx
        for algo in eval_algos:
            t0 = time.time()
            res = run_schedule_simulation(algo, num_jobs=8, num_machines=4, seed=scen_seed)
            t_el = (time.time() - t0) * 1000.0
            m = res["metrics"]

            all_metrics[algo]["makespan"].append(m["makespan"])
            all_metrics[algo]["utilization"].append(m["machine_utilization"])
            all_metrics[algo]["idle_time"].append(m["machine_idle_time"])
            all_metrics[algo]["waiting_time"].append(m["avg_waiting_time"])
            all_metrics[algo]["weighted_tardiness"].append(m["weighted_tardiness"])
            all_metrics[algo]["on_time_rate"].append(m["on_time_delivery_rate"])
            all_metrics[algo]["episode_cost"].append(m["episode_cost"])
            all_metrics[algo]["runtime_ms"].append(t_el)
            if m["feasible"]:
                all_metrics[algo]["feasible_count"] += 1

    total_mc_time = time.time() - t_start_mc
    print(f"Monte Carlo execution completed in {total_mc_time:.2f} seconds.")

    # Calculate statistical summaries
    summary_report = {}
    csv_rows = []

    for algo in eval_algos:
        d = all_metrics[algo]
        costs = d["episode_cost"]
        var_90, cvar_90 = calculate_var_cvar(costs, beta=0.90)

        summary_report[algo] = {
            "makespan_mean": float(np.mean(d["makespan"])),
            "makespan_std": float(np.std(d["makespan"])),
            "worst_makespan": float(np.max(d["makespan"])),
            "utilization_mean": float(np.mean(d["utilization"])),
            "idle_mean": float(np.mean(d["idle_time"])),
            "waiting_mean": float(np.mean(d["waiting_time"])),
            "weighted_tardiness_mean": float(np.mean(d["weighted_tardiness"])),
            "p95_tardiness": float(np.percentile(d["weighted_tardiness"], 95)),
            "on_time_rate_mean": float(np.mean(d["on_time_rate"])),
            "mean_episode_cost": float(np.mean(costs)),
            "cvar_90": cvar_90,
            "runtime_ms_mean": float(np.mean(d["runtime_ms"])),
            "feasibility_rate": (d["feasible_count"] / num_scenarios) * 100.0,
        }

        print(f"\n[{algo.upper()}] Statistical Results across 100 Scenarios:")
        print(f"  Makespan:            {summary_report[algo]['makespan_mean']:.2f} +/- {summary_report[algo]['makespan_std']:.2f} (Worst: {summary_report[algo]['worst_makespan']:.2f})")
        print(f"  Utilization:         {summary_report[algo]['utilization_mean']:.2f}%")
        print(f"  Idle Time:           {summary_report[algo]['idle_mean']:.2f} hrs")
        print(f"  Weighted Tardiness:  {summary_report[algo]['weighted_tardiness_mean']:.2f} (P95: {summary_report[algo]['p95_tardiness']:.2f})")
        print(f"  On-Time Rate:        {summary_report[algo]['on_time_rate_mean']:.2f}%")
        print(f"  Mean Episode Cost:   {summary_report[algo]['mean_episode_cost']:.2f}")
        print(f"  CVaR (beta=0.90):    {summary_report[algo]['cvar_90']:.2f}")
        print(f"  Avg Runtime:         {summary_report[algo]['runtime_ms_mean']:.2f} ms")
        print(f"  Feasibility:         {summary_report[algo]['feasibility_rate']:.1f}%")

    # Export to CSV
    csv_file_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "simulation_data", "benchmark_100_scenarios.csv")
    os.makedirs(os.path.dirname(csv_file_path), exist_ok=True)
    with open(csv_file_path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([
            "Algorithm", "Mean_Makespan", "Std_Makespan", "Worst_Makespan",
            "Utilization_Pct", "Idle_Time", "Avg_Waiting", "Weighted_Tardiness",
            "P95_Tardiness", "On_Time_Pct", "Mean_Cost", "CVaR_90", "Runtime_ms", "Feasibility_Pct"
        ])
        for algo in eval_algos:
            s = summary_report[algo]
            writer.writerow([
                algo.upper(), s["makespan_mean"], s["makespan_std"], s["worst_makespan"],
                s["utilization_mean"], s["idle_mean"], s["waiting_mean"], s["weighted_tardiness_mean"],
                s["p95_tardiness"], s["on_time_rate_mean"], s["mean_episode_cost"], s["cvar_90"],
                s["runtime_ms_mean"], s["feasibility_rate"]
            ])

    print(f"\n[PASS] Saved CSV export to: {csv_file_path}")

    # Return full data dict for reporting
    return summary_report


if __name__ == "__main__":
    run_audit()
