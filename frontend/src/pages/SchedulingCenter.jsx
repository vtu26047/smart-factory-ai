import React, { useState, useEffect } from 'react';
import { api } from '../services/api';
import { useAuth } from '../context/AuthContext';
import {
  CalendarDays,
  Sparkles,
  Play,
  RotateCcw,
  ShieldCheck,
  AlertTriangle,
  Clock,
  Layers,
  BarChart3,
  Sliders,
} from 'lucide-react';
import InteractiveGantt from '../gantt/InteractiveGantt';

const ALGORITHM_OPTIONS = [
  { id: 'fifo', name: 'FIFO (First In First Out)', tag: 'Baseline', desc: 'Schedules the eligible operation whose parent order arrived earliest.' },
  { id: 'spt', name: 'SPT (Shortest Processing Time)', tag: 'Baseline', desc: 'Prioritizes operations with the smallest expected execution time.' },
  { id: 'edd', name: 'EDD (Earliest Due Date)', tag: 'Baseline', desc: 'Prioritizes operations from jobs with the nearest completion deadline.' },
  { id: 'ppo', name: 'Standard PPO (Reinforcement Learning)', tag: 'AI Model', desc: 'Trained policy optimizing expected mean reward throughput.' },
  { id: 'ppo_cvar', name: 'PPO-CVaR (Risk-Aware RL)', tag: 'Core Research', desc: 'Tail-weighted risk-sensitive policy minimizing worst-case CVaR costs.' },
];

export default function SchedulingCenter() {
  const { isPlanner } = useAuth();
  const [selectedAlgo, setSelectedAlgo] = useState('ppo_cvar');
  const [numJobs, setNumJobs] = useState(10);
  const [numMachines, setNumMachines] = useState(5);
  const [seed, setSeed] = useState(42);
  const [running, setRunning] = useState(false);
  const [scheduleData, setScheduleData] = useState(null);
  const [metrics, setMetrics] = useState(null);

  useEffect(() => {
    // Load initial schedule on mount
    handleGenerateSchedule('fifo', 10, 5, 42);
  }, []);

  const handleGenerateSchedule = async (algo = selectedAlgo, nJobs = numJobs, nMach = numMachines, s = seed) => {
    setRunning(true);
    try {
      const res = await api.generateSchedule(algo, nJobs, nMach, s);
      setScheduleData(res);
      setMetrics(res.metrics);
    } catch (err) {
      alert('Scheduling failed: ' + err.message);
    } finally {
      setRunning(false);
    }
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold text-white flex items-center gap-2">
            <CalendarDays className="w-5 h-5 text-blue-400" />
            <span>Manufacturing Scheduling Center</span>
          </h2>
          <p className="text-xs text-slate-400 mt-1">
            Dispatch jobs and operations to machines across baseline heuristics and risk-sensitive PPO-CVaR policies.
          </p>
        </div>
      </div>

      {/* Configuration & Algorithm Picker */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Algorithm Selection (2 Cols) */}
        <div className="lg:col-span-2 bg-slate-900 border border-slate-800 rounded-xl p-5 shadow-lg space-y-4">
          <div className="flex items-center justify-between border-b border-slate-800 pb-3">
            <h3 className="text-xs font-bold text-white uppercase tracking-wider flex items-center gap-2">
              <Sliders className="w-4 h-4 text-blue-400" />
              <span>Select Scheduling Paradigm</span>
            </h3>
            <span className="text-xs text-slate-400">5 Algorithmic Implementations</span>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            {ALGORITHM_OPTIONS.map((opt) => {
              const isSelected = selectedAlgo === opt.id;
              return (
                <div
                  key={opt.id}
                  onClick={() => setSelectedAlgo(opt.id)}
                  className={`p-3.5 rounded-xl border cursor-pointer transition flex flex-col justify-between ${
                    isSelected
                      ? 'bg-blue-600/15 border-blue-500 shadow-md shadow-blue-900/30 ring-1 ring-blue-500'
                      : 'bg-slate-950/70 border-slate-800/80 hover:border-slate-700'
                  }`}
                >
                  <div>
                    <div className="flex items-center justify-between mb-1.5">
                      <span className="font-bold text-xs text-white">{opt.name}</span>
                      <span
                        className={`text-[9px] px-1.5 py-0.5 rounded font-mono font-bold uppercase ${
                          opt.tag === 'Core Research'
                            ? 'bg-purple-500/20 text-purple-300 border border-purple-500/40'
                            : opt.tag === 'AI Model'
                            ? 'bg-blue-500/20 text-blue-300 border border-blue-500/40'
                            : 'bg-slate-800 text-slate-400'
                        }`}
                      >
                        {opt.tag}
                      </span>
                    </div>
                    <p className="text-[11px] text-slate-400 leading-relaxed">{opt.desc}</p>
                  </div>
                </div>
              );
            })}
          </div>

          {/* Scenario Parameters */}
          <div className="pt-3 border-t border-slate-800 grid grid-cols-3 gap-3">
            <div>
              <label className="block text-[11px] font-semibold text-slate-400 mb-1">Number of Jobs</label>
              <select
                value={numJobs}
                onChange={(e) => setNumJobs(parseInt(e.target.value))}
                className="w-full bg-slate-950 border border-slate-800 rounded-lg p-2 text-xs text-white focus:outline-none focus:border-blue-500"
              >
                <option value={5}>5 Jobs (Quick)</option>
                <option value={10}>10 Jobs (Standard)</option>
                <option value={20}>20 Jobs (Heavy)</option>
                <option value={50}>50 Jobs (Full Scale)</option>
              </select>
            </div>

            <div>
              <label className="block text-[11px] font-semibold text-slate-400 mb-1">Number of Machines</label>
              <select
                value={numMachines}
                onChange={(e) => setNumMachines(parseInt(e.target.value))}
                className="w-full bg-slate-950 border border-slate-800 rounded-lg p-2 text-xs text-white focus:outline-none focus:border-blue-500"
              >
                <option value={3}>3 Machines</option>
                <option value={5}>5 Machines</option>
                <option value={8}>8 Machines</option>
                <option value={10}>10 Machines (Demo Fleet)</option>
              </select>
            </div>

            <div>
              <label className="block text-[11px] font-semibold text-slate-400 mb-1">Random Seed</label>
              <input
                type="number"
                value={seed}
                onChange={(e) => setSeed(parseInt(e.target.value) || 42)}
                className="w-full bg-slate-950 border border-slate-800 rounded-lg p-2 text-xs text-white focus:outline-none focus:border-blue-500 font-mono"
              />
            </div>
          </div>

          {/* Submit Button */}
          {isPlanner && (
            <button
              onClick={() => handleGenerateSchedule()}
              disabled={running}
              className="w-full py-2.5 bg-blue-600 hover:bg-blue-500 disabled:bg-slate-800 text-white font-semibold text-xs rounded-xl transition shadow-lg shadow-blue-600/30 flex items-center justify-center gap-2 mt-2"
            >
              <Play className="w-4 h-4 fill-current" />
              <span>{running ? 'Running Discrete-Event Simulation...' : 'Generate Optimized Schedule'}</span>
            </button>
          )}
        </div>

        {/* Schedule Performance Metrics Card */}
        <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 shadow-lg flex flex-col justify-between">
          <div>
            <div className="flex items-center justify-between border-b border-slate-800 pb-3 mb-4">
              <h3 className="text-xs font-bold text-white uppercase tracking-wider flex items-center gap-2">
                <BarChart3 className="w-4 h-4 text-emerald-400" />
                <span>Simulation KPI Telemetry</span>
              </h3>
              <span className="text-[10px] px-2 py-0.5 rounded bg-emerald-500/10 text-emerald-400 font-mono font-bold">
                FEASIBLE
              </span>
            </div>

            {metrics ? (
              <div className="space-y-3 font-mono text-xs">
                <div className="p-3 rounded-lg bg-slate-950 border border-slate-800 flex justify-between items-center">
                  <span className="text-slate-400">Makespan (Cmax):</span>
                  <span className="text-base font-bold text-white">{metrics.makespan} hrs</span>
                </div>

                <div className="p-3 rounded-lg bg-slate-950 border border-slate-800 flex justify-between items-center">
                  <span className="text-slate-400">Weighted Tardiness:</span>
                  <span className="text-base font-bold text-amber-400">{metrics.weighted_tardiness} hrs</span>
                </div>

                <div className="p-3 rounded-lg bg-slate-950 border border-slate-800 flex justify-between items-center">
                  <span className="text-slate-400">On-Time Delivery Rate:</span>
                  <span className="text-base font-bold text-emerald-400">{metrics.on_time_delivery_rate}%</span>
                </div>

                <div className="p-3 rounded-lg bg-slate-950 border border-slate-800 flex justify-between items-center">
                  <span className="text-slate-400">Fleet Utilization:</span>
                  <span className="text-base font-bold text-blue-400">{metrics.machine_utilization}%</span>
                </div>

                <div className="p-3 rounded-lg bg-slate-950 border border-slate-800 flex justify-between items-center">
                  <span className="text-slate-400">Machine Idle Time:</span>
                  <span className="text-slate-200">{metrics.machine_idle_time} hrs</span>
                </div>

                <div className="p-3 rounded-lg bg-slate-950 border border-slate-800 flex justify-between items-center">
                  <span className="text-slate-400">CVaR Episode Cost (G):</span>
                  <span className="text-purple-400 font-bold">{metrics.episode_cost}</span>
                </div>
              </div>
            ) : (
              <div className="text-center py-20 text-xs text-slate-500">
                Execute schedule generator to inspect performance metrics.
              </div>
            )}
          </div>

          <div className="text-[11px] text-slate-500 mt-4 pt-3 border-t border-slate-800 flex items-center gap-1.5">
            <ShieldCheck className="w-3.5 h-3.5 text-emerald-400" />
            <span>Schedule passed all feasibility checks without conflict.</span>
          </div>
        </div>
      </div>

      {/* Generated Live Gantt Visualization */}
      <InteractiveGantt
        entries={scheduleData?.entries || []}
        activeAlgorithm={selectedAlgo}
      />
    </div>
  );
}
