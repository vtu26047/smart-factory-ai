"""
Multi-Agent Manufacturing Architecture.
Implements:
1. JobAgent (Tracks arrivals, deadlines, dependencies, urgency metrics)
2. MachineAgent (Monitors availability, health, breakdowns, maintenance)
3. CoordinatorAgent (Orchestrates policy decisions, resolves conflicts, handles dynamic rescheduling)
"""

import time
import logging
from typing import Dict, List, Any, Optional, Tuple

logger = logging.getLogger(__name__)


class JobAgent:
    """
    Logical Job Agent.
    Monitors all active and incoming job orders in the plant.
    """

    def __init__(self, agent_id: str = "job-agent-core"):
        self.agent_id = agent_id
        self.job_registry: Dict[str, Dict[str, Any]] = {}

    def sync_jobs(self, jobs: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Registers and updates job states from the simulation or database."""
        self.job_registry = {j["id"]: j for j in jobs}
        return {
            "total_jobs": len(self.job_registry),
            "pending": sum(1 for j in jobs if j.get("status") == "pending"),
            "in_progress": sum(1 for j in jobs if j.get("status") == "in_progress"),
            "completed": sum(1 for j in jobs if j.get("status") == "completed"),
        }

    def evaluate_eligible_jobs(self, current_time: float) -> List[Dict[str, Any]]:
        """
        Calculates dynamic urgency:
        Urgency = (Remaining Operations Processing Time / max(0.1, Time Remaining to Due Date)) * Priority Weight
        """
        eligible = []
        for job_id, job in self.job_registry.items():
            if job.get("status") in ("completed", "cancelled"):
                continue
            if job.get("arrival_time", 0.0) > current_time:
                continue

            ops = job.get("operations", [])
            op_idx = job.get("current_op_idx", 0)

            if op_idx < len(ops):
                cur_op = ops[op_idx]
                if cur_op.get("status") == "pending":
                    # Check predecessor operation
                    if op_idx == 0 or ops[op_idx - 1].get("status") == "completed":
                        time_left = max(0.1, job.get("due_date", 100.0) - current_time)
                        rem_work = sum(
                            o.get("processing_time", 1.0)
                            for o in ops[op_idx:]
                            if o.get("status") != "completed"
                        )
                        priority_mult = {1: 1.0, 2: 1.5, 3: 2.2, 4: 3.5}.get(job.get("priority", 2), 1.0)
                        urgency_score = round((rem_work / time_left) * priority_mult, 2)

                        eligible.append({
                            "job_id": job_id,
                            "job_name": job.get("name"),
                            "priority": job.get("priority"),
                            "priority_label": job.get("priority_label", "medium"),
                            "due_date": job.get("due_date"),
                            "urgency_score": urgency_score,
                            "current_op_id": cur_op.get("id"),
                            "sequence_number": cur_op.get("sequence_number", op_idx + 1),
                            "required_type": cur_op.get("required_type"),
                            "processing_time": cur_op.get("processing_time"),
                        })

        # Rank by highest urgency score first
        eligible.sort(key=lambda x: -x["urgency_score"])
        return eligible

    def create_status_message(self, current_time: float) -> Dict[str, Any]:
        eligible = self.evaluate_eligible_jobs(current_time)
        return {
            "sender": self.agent_id,
            "recipient": "coordinator",
            "message_type": "JOB_ELIGIBILITY_UPDATE",
            "simulation_time": round(current_time, 2),
            "payload": {
                "active_eligible_count": len(eligible),
                "urgent_orders": [e["job_id"] for e in eligible if e["priority"] == 4],
                "top_urgent_job": eligible[0]["job_id"] if eligible else None,
                "eligible_candidates": eligible[:8],
            }
        }


class MachineAgent:
    """
    Logical Machine Agent.
    Monitors workcenter statuses, operating times, breakdowns, and maintenance cycles.
    """

    def __init__(self, agent_id: str = "machine-agent-core"):
        self.agent_id = agent_id
        self.machine_registry: Dict[str, Dict[str, Any]] = {}

    def sync_machines(self, machines: List[Dict[str, Any]]):
        self.machine_registry = {m["id"]: m for m in machines}

    def get_available_workcenters(self) -> List[Dict[str, Any]]:
        return [m for m in self.machine_registry.values() if m.get("status") == "available"]

    def create_status_message(self, current_time: float) -> Dict[str, Any]:
        available = self.get_available_workcenters()
        breakdowns = [m["id"] for m in self.machine_registry.values() if m.get("status") == "breakdown"]
        maintenance = [m["id"] for m in self.machine_registry.values() if m.get("status") == "maintenance"]
        busy = [m["id"] for m in self.machine_registry.values() if m.get("status") == "busy"]

        return {
            "sender": self.agent_id,
            "recipient": "coordinator",
            "message_type": "MACHINE_FLEET_STATUS",
            "simulation_time": round(current_time, 2),
            "payload": {
                "total_machines": len(self.machine_registry),
                "available_count": len(available),
                "busy_count": len(busy),
                "breakdown_machines": breakdowns,
                "maintenance_machines": maintenance,
                "available_machines": [
                    {"id": m["id"], "name": m["name"], "type": m["type"], "speed": m.get("processing_speed", 1.0)}
                    for m in available
                ],
            }
        }


class CentralCoordinatorAgent:
    """
    Central Coordinator Agent.
    Aggregates messages from JobAgent & MachineAgent, maintains the global factory state,
    validates candidate assignments against domain rules, and logs decision audits.
    """

    def __init__(self, coordinator_id: str = "central-coordinator"):
        self.coordinator_id = coordinator_id
        self.job_agent = JobAgent()
        self.machine_agent = MachineAgent()
        self.message_bus: List[Dict[str, Any]] = []
        self.decision_log: List[Dict[str, Any]] = []
        self.active_allocations: Dict[str, str] = {}  # machine_id -> job_id

    def log_message(self, message: Dict[str, Any]):
        message["timestamp"] = time.strftime("%Y-%m-%d %H:%M:%S")
        self.message_bus.append(message)
        if len(self.message_bus) > 300:
            self.message_bus = self.message_bus[-300:]

    def process_telemetry(self, jobs: List[Dict[str, Any]], machines: List[Dict[str, Any]], current_time: float):
        self.job_agent.sync_jobs(jobs)
        self.machine_agent.sync_machines(machines)

        job_msg = self.job_agent.create_status_message(current_time)
        machine_msg = self.machine_agent.create_status_message(current_time)

        self.log_message(job_msg)
        self.log_message(machine_msg)

        # Update active allocations
        self.active_allocations = {
            m["id"]: m.get("current_job_id") for m in machines if m.get("status") == "busy" and m.get("current_job_id")
        }

    def validate_action(
        self, job: Dict[str, Any], machine: Dict[str, Any], current_time: float
    ) -> Tuple[bool, str]:
        """Strict domain verification before any physical assignment."""
        # Check machine status
        if machine.get("status") != "available":
            return False, f"Machine {machine.get('id')} is currently {machine.get('status')}."

        # Check machine allocation lock
        if machine.get("id") in self.active_allocations:
            return False, f"Machine {machine.get('id')} is already allocated to Job {self.active_allocations[machine.get('id')]}."

        # Check job arrival
        if job.get("arrival_time", 0.0) > current_time:
            return False, f"Job {job.get('id')} arrives at {job.get('arrival_time')}, current time is {current_time}."

        # Check current operation
        ops = job.get("operations", [])
        op_idx = job.get("current_op_idx", 0)
        if op_idx >= len(ops):
            return False, f"Job {job.get('id')} has completed all designated operations."

        cur_op = ops[op_idx]
        if cur_op.get("status") != "pending":
            return False, f"Operation {cur_op.get('id')} is already {cur_op.get('status')}."

        # Check Predecessor Precedence
        if op_idx > 0 and ops[op_idx - 1].get("status") != "completed":
            return False, f"Predecessor Operation {ops[op_idx - 1].get('id')} has not completed yet."

        # Check Machine Capability Compatibility
        if machine.get("type") != cur_op.get("required_type"):
            return False, f"Incompatible machine: required {cur_op.get('required_type')} but machine provides {machine.get('type')}."

        return True, "Assignment validation passed successfully."

    def log_scheduling_decision(
        self,
        algorithm: str,
        job_id: str,
        operation_id: str,
        machine_id: str,
        start_time: float,
        end_time: float,
        reason: str,
    ):
        decision = {
            "decision_id": len(self.decision_log) + 1,
            "algorithm": algorithm,
            "job_id": job_id,
            "operation_id": operation_id,
            "machine_id": machine_id,
            "start_time": round(start_time, 2),
            "end_time": round(end_time, 2),
            "reason": reason,
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        }
        self.decision_log.append(decision)
        if len(self.decision_log) > 200:
            self.decision_log = self.decision_log[-200:]

        self.log_message({
            "sender": self.coordinator_id,
            "recipient": "plant_floor",
            "message_type": "DISPATCH_DECISION",
            "simulation_time": round(start_time, 2),
            "payload": decision,
        })
        return decision

    def get_multi_agent_status(self) -> Dict[str, Any]:
        return {
            "coordinator": {
                "id": self.coordinator_id,
                "status": "ONLINE",
                "total_decisions": len(self.decision_log),
                "active_allocations": len(self.active_allocations),
            },
            "job_agent": {
                "id": self.job_agent.agent_id,
                "status": "ONLINE",
                "registered_jobs": len(self.job_agent.job_registry),
            },
            "machine_agent": {
                "id": self.machine_agent.agent_id,
                "status": "ONLINE",
                "registered_machines": len(self.machine_agent.machine_registry),
            },
            "recent_messages": self.message_bus[-15:],
            "recent_decisions": self.decision_log[-10:],
        }
