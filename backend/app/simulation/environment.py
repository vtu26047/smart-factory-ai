"""
Discrete-Event Job Shop Scheduling Environment.
Implements a Gymnasium-compatible environment for multi-agent dynamic job shop manufacturing.
Supports:
- Variable processing times & setup times
- Sequential operation precedence constraints
- Machine compatibility & eligibility constraints
- Machine breakdowns & stochastic recovery
- Scheduled preventive maintenance periods
- Dynamic random job arrivals & urgent rush jobs
- Action masking for strictly valid assignments + WAIT action
- Comprehensive state vector (machine + job + global features)
- Multi-objective reward function
- Exact episode cost calculation for CVaR risk assessment
"""

import gymnasium as gym
import numpy as np
from gymnasium import spaces
from typing import Optional, Dict, List, Tuple, Any


class JobShopEnv(gym.Env):
    """
    Gymnasium environment for Dynamic Job Shop Scheduling with Risk-Sensitivity (CVaR).
    """
    metadata = {"render_modes": ["human"]}

    def __init__(
        self,
        num_jobs: int = 10,
        num_machines: int = 5,
        max_ops_per_job: int = 4,
        processing_time_range: Tuple[float, float] = (2.0, 10.0),
        due_date_tightness: float = 1.5,
        breakdown_prob: float = 0.05,
        maintenance_duration: float = 5.0,
        urgent_job_prob: float = 0.15,
        seed: Optional[int] = 42,
        cost_weights: Optional[Dict[str, float]] = None,
        reward_weights: Optional[Dict[str, float]] = None,
    ):
        super().__init__()
        self.num_jobs = num_jobs
        self.num_machines = num_machines
        self.max_ops_per_job = max_ops_per_job
        self.pt_min, self.pt_max = processing_time_range
        self.due_date_tightness = due_date_tightness
        self.breakdown_prob = breakdown_prob
        self.maintenance_duration = maintenance_duration
        self.urgent_job_prob = urgent_job_prob
        self.seed_val = seed
        self.rng = np.random.default_rng(seed)

        # Cost weights for episode cost: G = alpha1 * Makespan + alpha2 * Weighted Tardiness + alpha3 * Total Machine Idle Time
        self.cost_weights = cost_weights or {
            "alpha1": 1.0,  # Makespan weight
            "alpha2": 1.5,  # Weighted tardiness weight
            "alpha3": 0.5,  # Machine idle time weight
        }

        # Multi-term normalized reward weights
        self.reward_weights = reward_weights or {
            "completed_op": 1.0,
            "on_time_bonus": 3.0,
            "tardiness_penalty": -2.0,
            "idle_penalty": -0.3,
            "waiting_penalty": -0.2,
        }

        # Action Space: (job_index * num_machines + machine_index) or WAIT action
        self.max_actions = self.num_jobs * self.num_machines + 1
        self.action_space = spaces.Discrete(self.max_actions)

        # State Representation:
        # Machine features: 5 per machine (status_code, remaining_time, utilization, is_available, queue_len)
        # Job features: 6 per job (waiting_time, remaining_ops, priority, time_to_due, is_eligible, next_op_pt)
        # Global features: 6 (current_time, total_backlog, active_jobs, completed_jobs, available_machines, total_work_left)
        self.machine_feat_dim = self.num_machines * 5
        self.job_feat_dim = self.num_jobs * 6
        self.global_feat_dim = 6
        self.obs_size = self.machine_feat_dim + self.job_feat_dim + self.global_feat_dim

        self.observation_space = spaces.Box(
            low=0.0, high=1.0, shape=(self.obs_size,), dtype=np.float32
        )

        # Environment dynamic state
        self.jobs: List[Dict[str, Any]] = []
        self.machines: List[Dict[str, Any]] = []
        self.current_time: float = 0.0
        self.completed_jobs: List[Dict[str, Any]] = []
        self.disruption_events: List[Dict[str, Any]] = []
        self.schedule_entries: List[Dict[str, Any]] = []
        self.step_count: int = 0
        self.max_steps: int = self.num_jobs * self.num_machines * self.max_ops_per_job * 4

    def reset(self, seed: Optional[int] = None, options: Optional[Dict] = None) -> Tuple[np.ndarray, Dict[str, Any]]:
        if seed is not None:
            self.seed_val = seed
            self.rng = np.random.default_rng(seed)

        self.current_time = 0.0
        self.step_count = 0
        self.completed_jobs = []
        self.disruption_events = []
        self.schedule_entries = []

        self._init_machines()
        self._init_jobs()
        self._advance_to_first_event()

        return self._get_obs(), self._get_info()

    def _init_machines(self):
        machine_types = ["cutting", "drilling", "milling", "welding", "painting", "assembly", "inspection"]
        self.machines = []
        for m in range(self.num_machines):
            m_type = machine_types[m % len(machine_types)]
            self.machines.append({
                "id": f"M{m+1:02d}",
                "index": m,
                "name": f"{m_type.capitalize()} Station {m+1}",
                "type": m_type,
                "status": "available",  # available, busy, breakdown, maintenance
                "busy_until": 0.0,
                "current_job_id": None,
                "current_op_id": None,
                "total_operating_time": 0.0,
                "total_idle_time": 0.0,
                "processing_speed": 1.0,
                "breakdown_until": 0.0,
                "maintenance_until": 0.0,
                "last_idle_start": 0.0,
            })

    def _init_jobs(self):
        self.jobs = []
        machine_types = [m["type"] for m in self.machines]

        for j in range(self.num_jobs):
            # 1: Low, 2: Medium, 3: High, 4: Urgent
            is_urgent = bool(self.rng.random() < self.urgent_job_prob)
            if is_urgent:
                priority = 4
                arrival_time = float(self.rng.uniform(0.0, 10.0))
            else:
                p_choice = int(self.rng.choice([1, 2, 3], p=[0.3, 0.45, 0.25]))
                priority = p_choice
                arrival_time = float(self.rng.uniform(0.0, max(1.0, self.num_jobs * 1.5))) if j > 0 else 0.0

            # Determine operations sequence
            num_ops = int(self.rng.integers(2, self.max_ops_per_job + 1))
            ops = []
            chosen_types = self.rng.choice(machine_types, size=num_ops, replace=True)
            total_nominal_pt = 0.0

            for seq, m_type in enumerate(chosen_types):
                pt = float(self.rng.uniform(self.pt_min, self.pt_max))
                total_nominal_pt += pt
                ops.append({
                    "id": f"J{j+1:03d}-OP{seq+1:02d}",
                    "sequence_number": seq + 1,
                    "name": f"{m_type.capitalize()}",
                    "required_type": m_type,
                    "processing_time": round(pt, 2),
                    "setup_time": round(float(self.rng.uniform(0.2, 0.8)), 2),
                    "status": "pending",  # pending, in_progress, completed
                    "start_time": None,
                    "end_time": None,
                    "assigned_machine_id": None,
                })

            due_date = round(arrival_time + total_nominal_pt * self.due_date_tightness * float(self.rng.uniform(0.9, 1.4)), 2)

            self.jobs.append({
                "id": f"J{j+1:03d}",
                "name": f"Product Order #{1000 + j + 1}",
                "customer_name": f"Client-{chr(65 + (j % 26))}",
                "arrival_time": round(arrival_time, 2),
                "due_date": due_date,
                "priority": priority,
                "priority_label": {1: "low", 2: "medium", 3: "high", 4: "urgent"}[priority],
                "operations": ops,
                "current_op_idx": 0,
                "status": "pending",  # pending, in_progress, completed, delayed
                "waiting_time": 0.0,
                "actual_completion_time": None,
                "total_tardiness": 0.0,
            })

        self.jobs.sort(key=lambda x: x["arrival_time"])

    def _advance_to_first_event(self):
        active_arrivals = [j["arrival_time"] for j in self.jobs if j["arrival_time"] <= self.current_time]
        if not active_arrivals and self.jobs:
            self.current_time = self.jobs[0]["arrival_time"]

    def get_eligible_assignments(self) -> List[Tuple[int, int]]:
        """
        Identify valid (job_idx, machine_idx) assignments strictly obeying:
        - Job has arrived
        - Predecessor operation is completed
        - Machine is compatible with operation requirement
        - Machine is currently available (not busy, not broken, not in maintenance)
        - Operation is not already started or completed
        """
        valid = []
        for j_idx, job in enumerate(self.jobs):
            if job["status"] in ("completed", "cancelled"):
                continue
            if job["arrival_time"] > self.current_time:
                continue
            op_idx = job["current_op_idx"]
            if op_idx >= len(job["operations"]):
                continue

            op = job["operations"][op_idx]
            if op["status"] != "pending":
                continue

            # Strict Precedence Constraint
            if op_idx > 0:
                prev_op = job["operations"][op_idx - 1]
                if prev_op["status"] != "completed":
                    continue

            # Match compatible available machines
            for m_idx, machine in enumerate(self.machines):
                if machine["status"] != "available":
                    continue
                if machine["type"] == op["required_type"]:
                    valid.append((j_idx, m_idx))

        return valid

    def get_action_mask(self) -> np.ndarray:
        """
        Action mask: 1 for valid assignments, 0 for invalid assignments.
        Last index is WAIT action, always allowed when no assignment can be made,
        or when delaying is strategic.
        """
        mask = np.zeros(self.max_actions, dtype=bool)
        eligible = self.get_eligible_assignments()
        for j_idx, m_idx in eligible:
            action_idx = j_idx * self.num_machines + m_idx
            if action_idx < self.max_actions - 1:
                mask[action_idx] = True

        # WAIT is valid always
        mask[-1] = True
        return mask

    def _get_obs(self) -> np.ndarray:
        obs = []
        max_time_scale = max(100.0, self.current_time + 50.0)

        # 1. Machine Features (5 per machine)
        for m in self.machines:
            # is_available
            obs.append(1.0 if m["status"] == "available" else 0.0)
            # remaining busy/breakdown time
            rem = max(0.0, max(m["busy_until"], m["breakdown_until"], m["maintenance_until"]) - self.current_time)
            obs.append(min(1.0, rem / max_time_scale))
            # utilization
            obs.append(min(1.0, m["total_operating_time"] / max(1.0, self.current_time)))
            # status code (0: avail, 0.33: busy, 0.66: breakdown, 1.0: maintenance)
            code_map = {"available": 0.0, "busy": 0.33, "breakdown": 0.66, "maintenance": 1.0}
            obs.append(code_map.get(m["status"], 0.0))
            # compatible queue depth
            queue_len = sum(
                1 for j in self.jobs
                if j["arrival_time"] <= self.current_time and j["status"] != "completed"
                and j["current_op_idx"] < len(j["operations"])
                and j["operations"][j["current_op_idx"]]["required_type"] == m["type"]
            )
            obs.append(min(1.0, queue_len / max(1.0, self.num_jobs)))

        # 2. Job Features (6 per job)
        eligible_jobs = set(j for j, _ in self.get_eligible_assignments())
        for j_idx, job in enumerate(self.jobs):
            # waiting time
            obs.append(min(1.0, job["waiting_time"] / max_time_scale))
            # remaining operations ratio
            rem_ops = max(0, len(job["operations"]) - job["current_op_idx"])
            obs.append(rem_ops / max(1.0, self.max_ops_per_job))
            # priority normalized (1-4 -> 0.0-1.0)
            obs.append((job["priority"] - 1.0) / 3.0)
            # time to due date
            time_to_due = max(0.0, job["due_date"] - self.current_time)
            obs.append(min(1.0, time_to_due / max_time_scale))
            # eligibility flag
            obs.append(1.0 if j_idx in eligible_jobs else 0.0)
            # processing time of current op
            if job["current_op_idx"] < len(job["operations"]):
                pt = job["operations"][job["current_op_idx"]]["processing_time"]
                obs.append(min(1.0, pt / self.pt_max))
            else:
                obs.append(0.0)

        # 3. Global Features (6)
        obs.append(min(1.0, self.current_time / max_time_scale))
        obs.append(len(eligible_jobs) / max(1.0, self.num_jobs))
        in_prog = sum(1 for j in self.jobs if j["status"] == "in_progress")
        obs.append(in_prog / max(1.0, self.num_jobs))
        comp = len(self.completed_jobs) / max(1.0, self.num_jobs)
        obs.append(comp)
        avail_m = sum(1 for m in self.machines if m["status"] == "available")
        obs.append(avail_m / max(1.0, self.num_machines))
        # Total outstanding processing work
        total_work = sum(
            sum(o["processing_time"] for o in j["operations"][j["current_op_idx"]:])
            for j in self.jobs if j["status"] != "completed"
        )
        norm_work = total_work / max(1.0, self.num_jobs * self.pt_max * self.max_ops_per_job)
        obs.append(min(1.0, norm_work))

        obs_arr = np.array(obs[:self.obs_size], dtype=np.float32)
        if len(obs_arr) < self.obs_size:
            obs_arr = np.pad(obs_arr, (0, self.obs_size - len(obs_arr)))
        return obs_arr

    def _get_info(self) -> Dict[str, Any]:
        return {
            "current_time": self.current_time,
            "completed_jobs": len(self.completed_jobs),
            "total_jobs": len(self.jobs),
            "action_mask": self.get_action_mask(),
            "eligible_assignments": len(self.get_eligible_assignments()),
        }

    def _update_events_and_completions(self):
        """Complete operations that have finished by current_time and update machine statuses."""
        # 1. Update machines finishing operations or maintenance/breakdown
        for m in self.machines:
            if m["status"] == "busy" and m["busy_until"] <= self.current_time:
                m["status"] = "available"
                m["current_job_id"] = None
                m["current_op_id"] = None
                m["last_idle_start"] = self.current_time

            elif m["status"] in ("breakdown", "maintenance"):
                until = max(m["breakdown_until"], m["maintenance_until"])
                if until <= self.current_time:
                    m["status"] = "available"
                    m["last_idle_start"] = self.current_time
                    self.disruption_events.append({
                        "type": "machine_recovery",
                        "time": self.current_time,
                        "machine_id": m["id"],
                        "description": f"Machine {m['name']} restored to active service.",
                    })

        # 2. Mark completed operations and update jobs
        for job in self.jobs:
            if job["status"] == "completed":
                continue

            for op in job["operations"]:
                if op["status"] == "in_progress" and op["end_time"] is not None and op["end_time"] <= self.current_time:
                    op["status"] = "completed"

            # Advance operation index
            while job["current_op_idx"] < len(job["operations"]) and job["operations"][job["current_op_idx"]]["status"] == "completed":
                job["current_op_idx"] += 1

            # Check if all operations for the job are finished
            if job["current_op_idx"] >= len(job["operations"]) and job["status"] != "completed":
                job["status"] = "completed"
                job["actual_completion_time"] = self.current_time
                job["total_tardiness"] = max(0.0, self.current_time - job["due_date"])
                if job not in self.completed_jobs:
                    self.completed_jobs.append(job)

    def _advance_clock(self):
        """Advance time to next critical discrete event."""
        future_times = []

        # Machine completion times
        for m in self.machines:
            if m["status"] == "busy" and m["busy_until"] > self.current_time:
                future_times.append(m["busy_until"])
            elif m["status"] == "breakdown" and m["breakdown_until"] > self.current_time:
                future_times.append(m["breakdown_until"])
            elif m["status"] == "maintenance" and m["maintenance_until"] > self.current_time:
                future_times.append(m["maintenance_until"])

        # Future job arrivals
        for j in self.jobs:
            if j["arrival_time"] > self.current_time:
                future_times.append(j["arrival_time"])

        if future_times:
            next_t = min(future_times)
            # Accumulate idle times for available machines between current_time and next_t
            delta = next_t - self.current_time
            for m in self.machines:
                if m["status"] == "available":
                    m["total_idle_time"] += delta
            self.current_time = next_t
        else:
            self.current_time += 1.0

    def step(self, action: int) -> Tuple[np.ndarray, float, bool, bool, Dict[str, Any]]:
        self.step_count += 1
        self._update_events_and_completions()

        reward = 0.0
        WAIT_ACTION = self.max_actions - 1

        if action == WAIT_ACTION:
            # Advance simulation to next discrete event
            self._advance_clock()
            self._update_events_and_completions()
            reward += self.reward_weights["waiting_penalty"]
        else:
            j_idx = action // self.num_machines
            m_idx = action % self.num_machines

            eligible = self.get_eligible_assignments()
            if (j_idx, m_idx) not in eligible:
                # Invalid action penalty
                reward -= 5.0
                self._advance_clock()
                self._update_events_and_completions()
            else:
                job = self.jobs[j_idx]
                machine = self.machines[m_idx]
                op_idx = job["current_op_idx"]
                op = job["operations"][op_idx]

                # Assign operation to machine
                start_t = max(self.current_time, job["arrival_time"])
                proc_duration = (op["processing_time"] / machine["processing_speed"]) + op["setup_time"]
                end_t = round(start_t + proc_duration, 2)

                op["status"] = "in_progress"
                op["start_time"] = start_t
                op["end_time"] = end_t
                op["assigned_machine_id"] = machine["id"]

                job["status"] = "in_progress"

                machine["status"] = "busy"
                machine["busy_until"] = end_t
                machine["current_job_id"] = job["id"]
                machine["current_op_id"] = op["id"]
                machine["total_operating_time"] += op["processing_time"]

                self.schedule_entries.append({
                    "job_id": job["id"],
                    "job_name": job["name"],
                    "operation_id": op["id"],
                    "sequence_number": op["sequence_number"],
                    "machine_id": machine["id"],
                    "machine_name": machine["name"],
                    "start_time": start_t,
                    "end_time": end_t,
                    "processing_time": op["processing_time"],
                    "priority": job["priority"],
                    "priority_label": job["priority_label"],
                    "due_date": job["due_date"],
                    "status": "scheduled",
                })

                reward += self.reward_weights["completed_op"]

                # Potential stochastic disruption during execution
                if self.rng.random() < self.breakdown_prob and machine["status"] == "busy":
                    repair_duration = float(self.rng.uniform(3.0, 8.0))
                    machine["status"] = "breakdown"
                    machine["breakdown_until"] = end_t + repair_duration
                    self.disruption_events.append({
                        "type": "machine_breakdown",
                        "time": start_t + 1.0,
                        "machine_id": machine["id"],
                        "description": f"Machine {machine['name']} suffered unexpected motor overheating breakdown.",
                        "repair_duration": repair_duration,
                    })

        # Update waiting times for jobs that have arrived
        for job in self.jobs:
            if job["arrival_time"] <= self.current_time and job["status"] in ("pending", "waiting"):
                job["waiting_time"] = self.current_time - job["arrival_time"]

        self._update_events_and_completions()

        # Tardiness / On-time rewards for newly completed jobs
        for job in self.jobs:
            if job["status"] == "completed" and not job.get("_reward_claimed"):
                job["_reward_claimed"] = True
                if job["total_tardiness"] <= 0.0:
                    reward += self.reward_weights["on_time_bonus"] * job["priority"]
                else:
                    reward += self.reward_weights["tardiness_penalty"] * (job["total_tardiness"] * 0.1) * job["priority"]

        # Idle penalty
        idle_count = sum(1 for m in self.machines if m["status"] == "available")
        reward += self.reward_weights["idle_penalty"] * (idle_count * 0.05)

        terminated = len(self.completed_jobs) == len(self.jobs)
        truncated = self.step_count >= self.max_steps and not terminated

        obs = self._get_obs()
        info = self._get_info()
        info["episode_cost"] = self.calculate_episode_cost()

        return obs, float(reward), terminated, truncated, info

    def calculate_episode_cost(self) -> float:
        """
        Exact risk-sensitive episode cost function from paper:
        G = alpha1 * Makespan + alpha2 * Weighted Tardiness + alpha3 * Total Machine Idle Time
        """
        makespan = max((j["actual_completion_time"] for j in self.completed_jobs), default=self.current_time)
        weighted_tardiness = sum(j["priority"] * max(0.0, j["total_tardiness"]) for j in self.jobs)
        total_idle = sum(m["total_idle_time"] for m in self.machines)

        cost = (
            self.cost_weights["alpha1"] * makespan +
            self.cost_weights["alpha2"] * weighted_tardiness +
            self.cost_weights["alpha3"] * total_idle
        )
        return float(cost)

    def get_metrics(self) -> Dict[str, Any]:
        """Calculates evaluation metrics across all jobs and machines."""
        completed = [j for j in self.jobs if j["status"] == "completed"]
        makespan = max((j["actual_completion_time"] for j in completed), default=self.current_time)
        weighted_tardiness = sum(j["priority"] * max(0.0, j["total_tardiness"]) for j in self.jobs)
        total_tardiness = sum(j["total_tardiness"] for j in self.jobs)
        on_time = sum(1 for j in completed if j["total_tardiness"] <= 0.0)
        on_time_rate = (on_time / len(completed) * 100.0) if completed else 0.0

        total_time = max(1.0, makespan)
        total_op_time = sum(m["total_operating_time"] for m in self.machines)
        avg_utilization = min(100.0, (total_op_time / (total_time * self.num_machines)) * 100.0)
        total_idle = sum(m["total_idle_time"] for m in self.machines)
        avg_wait = float(np.mean([j["waiting_time"] for j in self.jobs])) if self.jobs else 0.0

        return {
            "makespan": round(float(makespan), 2),
            "weighted_tardiness": round(float(weighted_tardiness), 2),
            "total_tardiness": round(float(total_tardiness), 2),
            "on_time_delivery_rate": round(float(on_time_rate), 2),
            "machine_utilization": round(float(avg_utilization), 2),
            "machine_idle_time": round(float(total_idle), 2),
            "avg_waiting_time": round(float(avg_wait), 2),
            "completed_jobs": len(completed),
            "total_jobs": len(self.jobs),
            "episode_cost": round(self.calculate_episode_cost(), 2),
        }
