"""
Smart Factory AI - Risk-Aware Intelligent Manufacturing Scheduling System.
Main FastAPI Application Entry Point.
"""

import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from app.database.base import Base, engine, SessionLocal
import app.models  # Ensure all SQLAlchemy models are registered
from app.websocket.manager import ws_manager
from app.utils.demo_data import seed_demo_data

# Ensure all database tables exist
Base.metadata.create_all(bind=engine)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Ensure demo accounts and factory baseline exist and have verified hashes
    db = SessionLocal()
    try:
        seed_demo_data(db)
    except Exception as e:
        print(f"[STARTUP] Notice during demo data seed: {e}")
    finally:
        db.close()
    yield


app = FastAPI(
    title="SMART FACTORY AI",
    version="1.0.0",
    description="Risk-Aware Intelligent Manufacturing Scheduling System using PPO with CVaR for Multi-Agent Systems",
    lifespan=lifespan,
)

# CORS configuration: Localhost origins + specific production Vercel domain from environment
allowed_origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "http://localhost:8000",
    "http://127.0.0.1:8000",
]

cors_env = os.getenv("CORS_ORIGINS", "") or os.getenv("FRONTEND_URL", "")
if cors_env:
    for origin in cors_env.split(","):
        cleaned = origin.strip().rstrip("/")
        if cleaned and cleaned not in allowed_origins:
            allowed_origins.append(cleaned)

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_origin_regex=r"^https?://(localhost|127\.0\.0\.1)(:\d+)?$",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register All API Routers
from app.routers.auth import router as auth_router
from app.routers.jobs import router as jobs_router
from app.routers.machines import router as machines_router
from app.routers.schedule import router as schedule_router
from app.routers.training import router as training_router
from app.routers.disruptions import router as disruptions_router
from app.routers.experiments import router as experiments_router
from app.routers.agents import router as agents_router
from app.routers.analytics import router as analytics_router
from app.routers.users import router as users_router
from app.routers.demo import router as demo_router

app.include_router(auth_router)
app.include_router(jobs_router)
app.include_router(machines_router)
app.include_router(schedule_router)
app.include_router(training_router)
app.include_router(disruptions_router)
app.include_router(experiments_router)
app.include_router(agents_router)
app.include_router(analytics_router)
app.include_router(users_router)
app.include_router(demo_router)


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "SMART FACTORY AI Backend",
        "version": "1.0.0",
        "database": "SQLite (PostgreSQL compatible ORM)",
        "multi_agent": "Active",
        "ppo_cvar_engine": "Ready",
    }


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await ws_manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            # Echo or process client heartbeats
            await websocket.send_json({"type": "PONG", "payload": data})
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket)
    except Exception:
        ws_manager.disconnect(websocket)
