"""
Demo Factory Dataset and Seed Generator.
Initializes:
- Default credentials (Admin, Planner, Viewer)
- 10 realistic factory machines with capabilities & speeds
- 20 multi-operation jobs with diverse processing routes & priority tiers
"""

from sqlalchemy.orm import Session
from app.models.user import User, UserRole
from app.models.machine import Machine, MachineCapability, MachineStatus
from app.models.job import Job, Operation, JobPriority, JobStatus
from app.core.security import get_password_hash

DEMO_USERS = [
    {"username": "admin", "email": "admin@smartfactory.ai", "password": "admin123", "full_name": "System Administrator", "role": UserRole.ADMIN},
    {"username": "planner", "email": "planner@smartfactory.ai", "password": "planner123", "full_name": "Operations Planner", "role": UserRole.PLANNER},
    {"username": "viewer", "email": "viewer@smartfactory.ai", "password": "viewer123", "full_name": "Factory Inspector", "role": UserRole.VIEWER},
]

DEMO_MACHINES = [
    {"id": "M01", "name": "CNC Laser Cutting Workcenter 1", "type": "cutting", "speed": 1.2, "caps": ["cutting", "slitting"]},
    {"id": "M02", "name": "Heavy Plasma Cutter 2", "type": "cutting", "speed": 1.0, "caps": ["cutting"]},
    {"id": "M03", "name": "Precision CNC Drilling Station 1", "type": "drilling", "speed": 1.1, "caps": ["drilling", "boring"]},
    {"id": "M04", "name": "Multi-Spindle Drill Press 2", "type": "drilling", "speed": 0.95, "caps": ["drilling"]},
    {"id": "M05", "name": "5-Axis CNC Milling Center 1", "type": "milling", "speed": 1.15, "caps": ["milling", "contouring"]},
    {"id": "M06", "name": "Robotic MIG/TIG Welding Cell", "type": "welding", "speed": 1.25, "caps": ["welding", "joining"]},
    {"id": "M07", "name": "Automated Powder Coating Paint Booth", "type": "painting", "speed": 1.0, "caps": ["painting", "coating"]},
    {"id": "M08", "name": "Modular Sub-Assembly Workcenter A", "type": "assembly", "speed": 1.0, "caps": ["assembly", "fastening"]},
    {"id": "M09", "name": "Robotic Final Assembly Line B", "type": "assembly", "speed": 1.1, "caps": ["assembly"]},
    {"id": "M10", "name": "Coordinate Measuring & Quality QA Station", "type": "inspection", "speed": 1.3, "caps": ["inspection", "quality"]},
]

# Standard realistic production routes
# Route A: Cutting -> Drilling -> Painting -> Assembly
# Route B: Cutting -> Welding -> Assembly -> Inspection
# Route C: Milling -> Drilling -> Assembly -> Inspection
DEMO_JOBS = [
    # Urgent Orders
    {
        "id": "J001", "name": "Emergency Aircraft Actuator", "customer": "AeroSpace Dynamics",
        "arrival": 0.0, "due": 32.0, "priority": JobPriority.URGENT,
        "ops": [("Cutting", "cutting", 4.0), ("Drilling", "drilling", 3.5), ("Welding", "welding", 5.0), ("Inspection", "inspection", 2.0)],
    },
    {
        "id": "J002", "name": "Critical Medical Ventilator Valve", "customer": "HealthTech Solutions",
        "arrival": 2.0, "due": 28.0, "priority": JobPriority.URGENT,
        "ops": [("Milling", "milling", 5.0), ("Drilling", "drilling", 3.0), ("Assembly", "assembly", 4.0), ("Inspection", "inspection", 2.5)],
    },
    # High Priority
    {
        "id": "J003", "name": "EV Inverter Heat Sink Block", "customer": "TeslaMotors Tech",
        "arrival": 1.0, "due": 45.0, "priority": JobPriority.HIGH,
        "ops": [("Milling", "milling", 6.5), ("Drilling", "drilling", 4.0), ("Painting", "painting", 3.5), ("Inspection", "inspection", 2.0)],
    },
    {
        "id": "J004", "name": "Turbocharger Impeller Casing", "customer": "Precision Engine Co",
        "arrival": 3.0, "due": 52.0, "priority": JobPriority.HIGH,
        "ops": [("Cutting", "cutting", 5.0), ("Milling", "milling", 7.0), ("Drilling", "drilling", 4.5), ("Inspection", "inspection", 3.0)],
    },
    {
        "id": "J005", "name": "Hydraulic Steering Armature", "customer": "Caterpillar Heavy",
        "arrival": 4.0, "due": 60.0, "priority": JobPriority.HIGH,
        "ops": [("Cutting", "cutting", 6.0), ("Welding", "welding", 6.5), ("Assembly", "assembly", 5.5), ("Inspection", "inspection", 2.0)],
    },
    # Medium Priority
    {
        "id": "J006", "name": "Automotive Transmission Shaft", "customer": "Bosch Mobility",
        "arrival": 5.0, "due": 65.0, "priority": JobPriority.MEDIUM,
        "ops": [("Cutting", "cutting", 4.5), ("Drilling", "drilling", 5.0), ("Painting", "painting", 4.0), ("Assembly", "assembly", 6.0)],
    },
    {
        "id": "J007", "name": "Industrial Gearbox Flange", "customer": "Siemens Energy",
        "arrival": 6.0, "due": 70.0, "priority": JobPriority.MEDIUM,
        "ops": [("Milling", "milling", 6.0), ("Drilling", "drilling", 4.0), ("Assembly", "assembly", 5.0), ("Inspection", "inspection", 2.0)],
    },
    {
        "id": "J008", "name": "Robotic Joint Bracket", "customer": "Kuka Robotics",
        "arrival": 7.0, "due": 72.0, "priority": JobPriority.MEDIUM,
        "ops": [("Cutting", "cutting", 4.0), ("Welding", "welding", 5.5), ("Assembly", "assembly", 4.5), ("Inspection", "inspection", 2.0)],
    },
    {
        "id": "J009", "name": "Centrifugal Pump Housing", "customer": "Grundfos Water",
        "arrival": 8.0, "due": 78.0, "priority": JobPriority.MEDIUM,
        "ops": [("Cutting", "cutting", 5.0), ("Drilling", "drilling", 4.5), ("Painting", "painting", 6.0), ("Assembly", "assembly", 5.0)],
    },
    {
        "id": "J010", "name": "Pneumatic Control Manifold", "customer": "Festo Automation",
        "arrival": 9.0, "due": 80.0, "priority": JobPriority.MEDIUM,
        "ops": [("Milling", "milling", 5.5), ("Drilling", "drilling", 5.0), ("Assembly", "assembly", 4.0), ("Inspection", "inspection", 2.0)],
    },
    {
        "id": "J011", "name": "Diesel Fuel Rail Distributor", "customer": "Cummins Power",
        "arrival": 10.0, "due": 85.0, "priority": JobPriority.MEDIUM,
        "ops": [("Cutting", "cutting", 4.0), ("Milling", "milling", 6.0), ("Drilling", "drilling", 4.5), ("Inspection", "inspection", 3.0)],
    },
    {
        "id": "J012", "name": "Wind Turbine Brake Caliper", "customer": "Vestas Wind",
        "arrival": 11.0, "due": 88.0, "priority": JobPriority.MEDIUM,
        "ops": [("Cutting", "cutting", 6.0), ("Welding", "welding", 7.0), ("Assembly", "assembly", 6.0), ("Inspection", "inspection", 2.5)],
    },
    {
        "id": "J013", "name": "High-Pressure Oil Sump", "customer": "Exxon Equipment",
        "arrival": 12.0, "due": 90.0, "priority": JobPriority.MEDIUM,
        "ops": [("Cutting", "cutting", 5.0), ("Welding", "welding", 5.0), ("Painting", "painting", 4.5), ("Inspection", "inspection", 2.0)],
    },
    {
        "id": "J014", "name": "Conveyor Roller Shaft Hub", "customer": "Amazon Logistics Sys",
        "arrival": 13.0, "due": 92.0, "priority": JobPriority.MEDIUM,
        "ops": [("Cutting", "cutting", 4.0), ("Drilling", "drilling", 4.0), ("Painting", "painting", 3.5), ("Assembly", "assembly", 4.0)],
    },
    {
        "id": "J015", "name": "Heavy Stator Mounting Frame", "customer": "ABB Power Grids",
        "arrival": 14.0, "due": 95.0, "priority": JobPriority.MEDIUM,
        "ops": [("Cutting", "cutting", 7.0), ("Welding", "welding", 6.5), ("Assembly", "assembly", 5.0), ("Inspection", "inspection", 3.0)],
    },
    # Low Priority Orders
    {
        "id": "J016", "name": "Standard Storage Enclosure Rack", "customer": "Rittal Enclosures",
        "arrival": 15.0, "due": 120.0, "priority": JobPriority.LOW,
        "ops": [("Cutting", "cutting", 4.0), ("Drilling", "drilling", 3.0), ("Painting", "painting", 5.0), ("Assembly", "assembly", 4.0)],
    },
    {
        "id": "J017", "name": "Ventilation Duct Baffle", "customer": "Carrier HVAC",
        "arrival": 16.0, "due": 125.0, "priority": JobPriority.LOW,
        "ops": [("Cutting", "cutting", 3.5), ("Welding", "welding", 4.0), ("Painting", "painting", 4.0), ("Assembly", "assembly", 3.0)],
    },
    {
        "id": "J018", "name": "Tooling Storage Shelf Bracket", "customer": "Internal Plant Store",
        "arrival": 17.0, "due": 130.0, "priority": JobPriority.LOW,
        "ops": [("Cutting", "cutting", 3.0), ("Drilling", "drilling", 3.0), ("Painting", "painting", 3.0)],
    },
    {
        "id": "J019", "name": "Cable Tray Support Strut", "customer": "Schneider Electric",
        "arrival": 18.0, "due": 135.0, "priority": JobPriority.LOW,
        "ops": [("Cutting", "cutting", 3.5), ("Drilling", "drilling", 3.5), ("Painting", "painting", 3.0)],
    },
    {
        "id": "J020", "name": "Secondary Guard Panel", "customer": "SafetyFirst Corp",
        "arrival": 20.0, "due": 140.0, "priority": JobPriority.LOW,
        "ops": [("Cutting", "cutting", 4.0), ("Welding", "welding", 3.5), ("Painting", "painting", 4.0)],
    },
]


def seed_demo_data(db: Session) -> Dict[str, Any]:
    """Populates users, machines, and jobs if tables are empty."""
    # 1. Users
    for u in DEMO_USERS:
        existing = db.query(User).filter(User.username == u["username"]).first()
        fresh_hash = get_password_hash(u["password"])
        if not existing:
            user = User(
                username=u["username"],
                email=u["email"],
                hashed_password=fresh_hash,
                full_name=u["full_name"],
                role=u["role"],
                is_active=True,
            )
            db.add(user)
        else:
            # Guarantee existing demo accounts have valid password hashes and active status
            existing.hashed_password = fresh_hash
            existing.email = u["email"]
            existing.full_name = u["full_name"]
            existing.role = u["role"]
            existing.is_active = True

    # 2. Machines
    machines_created = 0
    for m_data in DEMO_MACHINES:
        m = db.query(Machine).filter(Machine.machine_id == m_data["id"]).first()
        if not m:
            m = Machine(
                machine_id=m_data["id"],
                name=m_data["name"],
                machine_type=m_data["type"],
                processing_speed=m_data["speed"],
                status=MachineStatus.AVAILABLE,
                is_available=True,
                utilization=0.0,
                total_operating_time=0.0,
                total_idle_time=0.0,
            )
            db.add(m)
            db.flush()
            for cap in m_data["caps"]:
                db.add(MachineCapability(machine_id=m.id, operation_type=cap))
            machines_created += 1

    # 3. Jobs
    jobs_created = 0
    for j_data in DEMO_JOBS:
        j = db.query(Job).filter(Job.job_id == j_data["id"]).first()
        if not j:
            j = Job(
                job_id=j_data["id"],
                name=j_data["name"],
                customer_name=j_data["customer"],
                arrival_time=j_data["arrival"],
                due_date=j_data["due"],
                priority=j_data["priority"],
                status=JobStatus.PENDING,
            )
            db.add(j)
            db.flush()

            prev_op_id = None
            for seq, (op_name, req_type, pt) in enumerate(j_data["ops"]):
                op = Operation(
                    operation_id=f"{j_data['id']}-OP{seq+1:02d}",
                    job_id=j.id,
                    sequence_number=seq + 1,
                    name=op_name,
                    eligible_machine_types=[req_type],
                    processing_time=pt,
                    setup_time=0.5,
                    predecessor_operation_id=prev_op_id,
                    status="pending",
                )
                db.add(op)
                db.flush()
                prev_op_id = op.id

            jobs_created += 1

    db.commit()
    return {
        "status": "success",
        "users": len(DEMO_USERS),
        "machines": db.query(Machine).count(),
        "jobs": db.query(Job).count(),
    }


def reset_demo_factory(db: Session) -> Dict[str, Any]:
    """Resets the factory database to a clean baseline state."""
    from app.models.schedule import Schedule, ScheduleEntry
    from app.models.event import ManufacturingEvent, MaintenanceRecord
    from app.models.experiment import AlgorithmComparison
    from app.models.training import TrainingRun
    from app.models.agent import AgentMessage

    db.query(ScheduleEntry).delete()
    db.query(Schedule).delete()
    db.query(ManufacturingEvent).delete()
    db.query(MaintenanceRecord).delete()
    db.query(Operation).delete()
    db.query(Job).delete()
    db.query(MachineCapability).delete()
    db.query(Machine).delete()
    db.query(AlgorithmComparison).delete()
    db.query(AgentMessage).delete()
    db.commit()

    return seed_demo_data(db)
