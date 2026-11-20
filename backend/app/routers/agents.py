from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List, Dict, Any
from app.database.base import get_db
from app.models.agent import AgentMessage
from app.agents.multi_agent_system import CentralCoordinatorAgent
from app.models.job import Job
from app.models.machine import Machine
from app.core.deps import get_current_user
from app.models.user import User

router = APIRouter(prefix="/agents", tags=["Multi-Agent System"])

_global_coordinator = CentralCoordinatorAgent()


@router.get("/status")
def get_agents_status(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    jobs = [
        {
            "id": j.job_id,
            "name": j.name,
            "priority": j.priority.value if hasattr(j.priority, "value") else j.priority,
            "due_date": j.due_date,
            "arrival_time": j.arrival_time,
            "status": j.status.value if hasattr(j.status, "value") else j.status,
            "current_op_idx": 0,
            "operations": [
                {
                    "id": o.operation_id,
                    "sequence_number": o.sequence_number,
                    "required_type": o.eligible_machine_types[0] if o.eligible_machine_types else "cutting",
                    "processing_time": o.processing_time,
                    "status": o.status.value if hasattr(o.status, "value") else o.status,
                }
                for o in j.operations
            ],
        }
        for j in db.query(Job).limit(20).all()
    ]

    machines = [
        {
            "id": m.machine_id,
            "name": m.name,
            "type": m.machine_type,
            "status": m.status.value if hasattr(m.status, "value") else m.status,
            "processing_speed": m.processing_speed,
            "busy_until": 0.0,
            "current_job_id": None,
        }
        for m in db.query(Machine).all()
    ]

    _global_coordinator.process_telemetry(jobs, machines, current_time=0.0)
    return _global_coordinator.get_multi_agent_status()


@router.get("/messages")
def get_agent_messages(limit: int = 50, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    messages = db.query(AgentMessage).order_by(AgentMessage.created_at.desc()).limit(limit).all()
    if messages:
        return [
            {
                "id": m.id,
                "sender": m.sender,
                "recipient": m.recipient,
                "type": m.message_type,
                "payload": m.payload,
                "simulation_time": m.simulation_time,
                "created_at": m.created_at.isoformat() if m.created_at else None,
            }
            for m in messages
        ]
    # Return live coordinator message bus if DB has no historical entries
    return _global_coordinator.message_bus[-limit:]
