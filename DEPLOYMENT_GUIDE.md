# SMART FACTORY AI - PRODUCTION DEPLOYMENT GUIDE

**Project Title:** Dynamic Job Shop Scheduling Using PPO with CVaR for Multi-Agent Manufacturing Systems  
**Architecture:** Decoupled Cloud Architecture (Vercel Frontend + Render Backend)

---

## 1. Architecture Overview

```
 [ College Project Supervisor / Client ]
                    │
                    ▼
     ┌─────────────────────────────┐
     │      VERCEL FRONTEND        │  <--- Permanent Public UI
     │  https://<app>.vercel.app   │  <--- Single Page Application (SPA)
     └──────────────┬──────────────┘
                    │
                    │ REST API & Auth (Bearer JWT)
                    ▼
     ┌─────────────────────────────┐
     │       RENDER BACKEND        │  <--- Permanent Public API
     │ https://<api>.onrender.com  │  <--- FastAPI + PyTorch RL Engine
     └──────────────┬──────────────┘
                    │
            ┌───────┴───────┐
            ▼               ▼
      [ SQLite DB ]    [ Pre-trained ]
      Auto-Seeded      PPO & PPO-CVaR
      on Startup       Models (.pt)
```

---

## 2. Step-by-Step Deployment Instructions

### STEP 1: Push Code to GitHub

1. If you haven't already initialized your repository on GitHub, create a new private or public repository named `smart-factory-ai`.
2. Open PowerShell in `smart-factory-ai`:
   ```powershell
   cd "smart-factory-ai"
   git init
   git add .
   git commit -m "feat: complete Smart Factory AI system with deployment configurations"
   git branch -M main
   git remote add origin https://github.com/<YOUR_GITHUB_USERNAME>/smart-factory-ai.git
   git push -u origin main
   ```

---

### STEP 2: Deploy Backend on Render (Free Web Service)

1. Sign up or log in at **[render.com](https://render.com)**.
2. Click **New +** > **Web Service**.
3. Connect your GitHub repository (`smart-factory-ai`).
4. Configure the service settings:
   - **Name:** `smart-factory-ai-backend` (or a name of your choice)
   - **Region:** Oregon (US West) or Frankfurt (EU)
   - **Branch:** `main`
   - **Root Directory:** `backend` *(Important: set this so Render runs inside the backend directory)*
   - **Runtime:** `Python 3`
   - **Build Command:**
     ```bash
     pip install --upgrade pip && pip install -r requirements.txt
     ```
   - **Start Command:**
     ```bash
     uvicorn app.main:app --host 0.0.0.0 --port $PORT
     ```
   - **Instance Type:** `Free`
5. Expand **Advanced** and add the following **Environment Variables**:
   | Key | Value | Notes |
   | :--- | :--- | :--- |
   | `PYTHON_VERSION` | `3.11.9` | Recommended stable Python version |
   | `SECRET_KEY` | *(Click "Generate" or enter random string)* | Used for JWT encryption |
   | `ALGORITHM` | `HS256` | JWT signing algorithm |
   | `ACCESS_TOKEN_EXPIRE_MINUTES` | `120` | Session lifetime |
   | `CORS_ORIGINS` | `http://localhost:5173` | You will update this with your Vercel URL in Step 4 |
6. Set **Health Check Path** to: `/health`
7. Click **Create Web Service**.
8. Wait for the build to finish (typically 1–2 minutes). Copy your live backend URL (e.g., `https://smart-factory-ai-backend.onrender.com`).

---

### STEP 3: Deploy Frontend on Vercel (Free Edge Network)

1. Sign up or log in at **[vercel.com](https://vercel.com)**.
2. Click **Add New...** > **Project**.
3. Select your GitHub repository (`smart-factory-ai`).
4. Configure the build settings:
   - **Framework Preset:** `Vite`
   - **Root Directory:** Click **Edit** and select `frontend`
   - **Build Command:** `npm run build` (detected automatically)
   - **Output Directory:** `dist` (detected automatically)
5. Expand **Environment Variables** and add:
   | Key | Value |
   | :--- | :--- |
   | `VITE_API_URL` | `https://smart-factory-ai-backend.onrender.com` *(Paste your Render URL from Step 2)* |
6. Click **Deploy**.
7. In ~30 seconds, your site will be live at `https://<project-name>.vercel.app`.

---

### STEP 4: Connect Backend CORS with Production Vercel Domain

1. Copy your Vercel public URL (e.g., `https://smart-factory-ai.vercel.app`).
2. Go back to your **Render Dashboard** > Select `smart-factory-ai-backend` > **Environment**.
3. Edit the `CORS_ORIGINS` variable:
   ```env
   CORS_ORIGINS=https://smart-factory-ai.vercel.app
   ```
   *(If you also want local development, use: `https://smart-factory-ai.vercel.app,http://localhost:5173`)*
4. Click **Save Changes**. Render will automatically restart your backend with the new allowed origin in ~15 seconds.

---

## 3. Persistent Storage & Database Configuration

### How SQLite Handles Free Cloud Hosting
- Render Free Tier instances use an **ephemeral disk** (resets if the service sleeps after 15 minutes of inactivity).
- **Your project is 100% resilient to this:**
  - `backend/app/main.py` runs an automatic `lifespan` startup hook that calls `seed_demo_data(db)` whenever the backend boots up.
  - This automatically recreates:
    - 3 Demo Users (`admin`, `planner`, `viewer`) with verified bcrypt passwords
    - 10 Factory Machines with full capabilities
    - 20 Multi-operation jobs
  - Your supervisor can log in immediately and test the application at any time without manual database migrations.

### Optional: Upgrading to Render Managed PostgreSQL (100% Permanent)
If you want database changes (like custom created jobs or new user registrations) to persist across server sleep:
1. In Render, click **New +** > **PostgreSQL Database**. Name it `smart-factory-db` (Free tier).
2. Copy the **Internal Database URL** (e.g., `postgresql://user:pass@host/db`).
3. In your Web Service Environment Variables, add:
   ```env
   DATABASE_URL=postgresql://user:pass@host/db
   ```
4. Because `psycopg2-binary` and SQLAlchemy ORM are already installed and configured, the app will instantly use PostgreSQL without any code changes!

---

## 4. Pre-Trained Reinforcement Learning Models

Your repository includes pre-trained Actor-Critic neural network models in `backend/trained_models/`:
- `ppo_active.pt` & `ppo_obs74_act33.pt` (Standard PPO Policy)
- `ppo_cvar_active.pt` & `ppo_cvar_obs74_act33.pt` (Risk-Sensitive PPO-CVaR Policy)

These models are tracked in git and automatically deployed with your backend. **Your college project supervisor does NOT need to train models during the demonstration.** Real-time inference executes on CPU in under 1 second.

---

## 5. Demonstration Checklist for Project Presentation

When presenting to your supervisor:

1. **Open Public URL:** Navigate to `https://<your-project>.vercel.app`.
2. **One-Click Demo Login:**
   - Click **ADMIN** (full factory scheduling, machine breakdown triggers, model management).
   - Or test **PLANNER** (scheduling and Gantt control) / **VIEWER** (read-only factory monitor).
3. **Showcase 5 Scheduling Paradigms:**
   - Navigate to **Scheduling Center** or **Live Gantt Chart**.
   - Compare FIFO, SPT, EDD, PPO, and PPO-CVaR.
4. **Demonstrate Dynamic Rescheduling under Disruptions:**
   - Go to **Disruptions Center**.
   - Inject a machine breakdown or urgent job.
   - Show how the Central Coordinator Agent and PPO-CVaR generate an updated conflict-free schedule in real time.
5. **Showcase Monte Carlo Experimental Validation:**
   - Open **Algorithm Comparison** to inspect the 100-scenario benchmark showing CVaR tail-risk reduction.
6. **Show Live API Documentation:**
   - Open `https://<your-backend>.onrender.com/docs` to demonstrate OpenAPI / Swagger documentation.
