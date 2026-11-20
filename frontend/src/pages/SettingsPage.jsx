import React, { useState } from 'react';
import { Settings, Sliders, Database, Cpu, ShieldCheck, CheckCircle2 } from 'lucide-react';

export default function SettingsPage() {
  const [alpha1, setAlpha1] = useState(1.0);
  const [alpha2, setAlpha2] = useState(1.5);
  const [alpha3, setAlpha3] = useState(0.5);
  const [saved, setSaved] = useState(false);

  const handleSave = (e) => {
    e.preventDefault();
    setSaved(true);
    setTimeout(() => setSaved(false), 3000);
  };

  return (
    <div className="space-y-6 max-w-4xl">
      {/* Header */}
      <div>
        <h2 className="text-xl font-bold text-white flex items-center gap-2">
          <Settings className="w-5 h-5 text-blue-400" />
          <span>System & Simulation Configuration</span>
        </h2>
        <p className="text-xs text-slate-400 mt-1">
          Adjust discrete-event simulation weights, cost formulas, and database connection settings.
        </p>
      </div>

      {saved && (
        <div className="p-3 bg-emerald-500/10 border border-emerald-500/30 rounded-xl text-emerald-300 text-xs flex items-center gap-2">
          <CheckCircle2 className="w-4 h-4 text-emerald-400" />
          <span>Configuration weights updated successfully.</span>
        </div>
      )}

      {/* Cost Objective Formula Configuration */}
      <div className="bg-slate-900 border border-slate-800 rounded-xl p-6 shadow-xl space-y-4">
        <div className="border-b border-slate-800 pb-3">
          <h3 className="text-sm font-bold text-white uppercase tracking-wider flex items-center gap-2">
            <Sliders className="w-4 h-4 text-blue-400" />
            <span>Episode Cost Objective Function Weights</span>
          </h3>
          <p className="text-xs text-slate-400 mt-1 font-mono">
            G = α1 × Makespan + α2 × Weighted Tardiness + α3 × Total Machine Idle Time
          </p>
        </div>

        <form onSubmit={handleSave} className="space-y-4">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div>
              <label className="block text-xs font-semibold text-slate-300 mb-1">
                α1: Makespan Weight
              </label>
              <input
                type="number"
                step="0.1"
                value={alpha1}
                onChange={(e) => setAlpha1(parseFloat(e.target.value))}
                className="w-full bg-slate-950 border border-slate-800 rounded-lg p-2 text-xs text-white font-mono"
              />
              <span className="text-[10px] text-slate-500 mt-0.5 block">Default: 1.0</span>
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-300 mb-1">
                α2: Weighted Tardiness
              </label>
              <input
                type="number"
                step="0.1"
                value={alpha2}
                onChange={(e) => setAlpha2(parseFloat(e.target.value))}
                className="w-full bg-slate-950 border border-slate-800 rounded-lg p-2 text-xs text-white font-mono"
              />
              <span className="text-[10px] text-slate-500 mt-0.5 block">Default: 1.5 (Penalizes late rush orders)</span>
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-300 mb-1">
                α3: Total Idle Time
              </label>
              <input
                type="number"
                step="0.1"
                value={alpha3}
                onChange={(e) => setAlpha3(parseFloat(e.target.value))}
                className="w-full bg-slate-950 border border-slate-800 rounded-lg p-2 text-xs text-white font-mono"
              />
              <span className="text-[10px] text-slate-500 mt-0.5 block">Default: 0.5 (Penalizes unused spindles)</span>
            </div>
          </div>

          <div className="pt-2">
            <button
              type="submit"
              className="px-4 py-2 bg-blue-600 hover:bg-blue-500 text-white rounded-lg text-xs font-semibold shadow-md transition"
            >
              Save Cost Parameters
            </button>
          </div>
        </form>
      </div>

      {/* System Technical Environment Information */}
      <div className="bg-slate-900 border border-slate-800 rounded-xl p-6 shadow-xl">
        <h3 className="text-sm font-bold text-white uppercase tracking-wider mb-4 flex items-center gap-2">
          <Database className="w-4 h-4 text-emerald-400" />
          <span>System Environment Specifications</span>
        </h3>

        <div className="grid grid-cols-2 gap-4 text-xs font-mono">
          <div className="p-3 bg-slate-950 rounded-lg border border-slate-800">
            <span className="text-slate-500 block text-[10px]">Database Architecture</span>
            <span className="text-white font-bold">SQLite / PostgreSQL ORM (SQLAlchemy)</span>
          </div>

          <div className="p-3 bg-slate-950 rounded-lg border border-slate-800">
            <span className="text-slate-500 block text-[10px]">Backend Framework</span>
            <span className="text-white font-bold">FastAPI + WebSockets + Uvicorn</span>
          </div>

          <div className="p-3 bg-slate-950 rounded-lg border border-slate-800">
            <span className="text-slate-500 block text-[10px]">Reinforcement Learning Engine</span>
            <span className="text-blue-400 font-bold">PyTorch 2.14 + Gymnasium 1.3</span>
          </div>

          <div className="p-3 bg-slate-950 rounded-lg border border-slate-800">
            <span className="text-slate-500 block text-[10px]">Frontend UI Framework</span>
            <span className="text-emerald-400 font-bold">React 18 + Vite + Tailwind CSS</span>
          </div>
        </div>
      </div>
    </div>
  );
}
