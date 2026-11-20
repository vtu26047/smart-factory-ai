import React, { useState, useEffect } from 'react';
import { api } from '../services/api';
import { useAuth } from '../context/AuthContext';
import {
  GraduationCap,
  Play,
  Square,
  Sparkles,
  Activity,
  History,
  Layers,
  CheckCircle2,
  AlertCircle,
  Sliders,
} from 'lucide-react';
import {
  ResponsiveContainer,
  LineChart,
  Line,
  XAxis,
  YAxis,
  Tooltip,
  Legend,
} from 'recharts';

export default function TrainingCenter() {
  const { isAdmin } = useAuth();
  const [algo, setAlgo] = useState('ppo_cvar');
  const [timesteps, setTimesteps] = useState(15000);
  const [lr, setLr] = useState(0.0003);
  const [batchSize, setBatchSize] = useState(64);
  const [beta, setBeta] = useState(0.90);
  const [lam, setLam] = useState(0.50);

  const [activeRunId, setActiveRunId] = useState(null);
  const [runStatus, setRunStatus] = useState(null);
  const [models, setModels] = useState([]);
  const [historyRuns, setHistoryRuns] = useState([]);
  const [polling, setPolling] = useState(false);

  useEffect(() => {
    fetchHistoryAndModels();
  }, []);

  useEffect(() => {
    let interval;
    if (activeRunId) {
      interval = setInterval(async () => {
        try {
          const status = await api.getTrainingStatus(activeRunId);
          setRunStatus(status);
          if (status.status === 'completed' || status.status === 'failed' || status.status === 'cancelled') {
            setActiveRunId(null);
            fetchHistoryAndModels();
          }
        } catch (err) {
          console.error(err);
        }
      }, 2000);
    }
    return () => clearInterval(interval);
  }, [activeRunId]);

  const fetchHistoryAndModels = async () => {
    try {
      const [hist, mods] = await Promise.all([api.getTrainingHistory(), api.getTrainedModels()]);
      setHistoryRuns(hist);
      setModels(mods);
    } catch (err) {
      console.error(err);
    }
  };

  const handleStartTraining = async () => {
    try {
      let res;
      if (algo === 'ppo_cvar') {
        res = await api.trainPPOCVaR(timesteps, lr, batchSize, beta, lam);
      } else {
        res = await api.trainPPO(timesteps, lr, batchSize);
      }
      setActiveRunId(res.run_id);
    } catch (err) {
      alert('Training failed to trigger: ' + err.message);
    }
  };

  const handleStopTraining = async () => {
    if (!activeRunId) return;
    try {
      await api.stopTraining(activeRunId);
      setActiveRunId(null);
    } catch (err) {
      alert('Stop training failed: ' + err.message);
    }
  };

  // Prepare chart data from history arrays
  const chartData = (runStatus?.reward_history || []).map((r, idx) => ({
    step: (idx + 1) * 1000,
    Reward: r,
    Cost: runStatus.cost_history?.[idx] || 0,
    CVaR: runStatus.cvar_history?.[idx] || 0,
  }));

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h2 className="text-xl font-bold text-white flex items-center gap-2">
          <GraduationCap className="w-5 h-5 text-blue-400" />
          <span>Reinforcement Learning Training Center</span>
        </h2>
        <p className="text-xs text-slate-400 mt-1">
          Train Actor-Critic neural networks using PPO or Risk-Sensitive PPO-CVaR with live trajectory monitoring and model checkpointing.
        </p>
      </div>

      {/* Configuration Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Training Parameters Form */}
        <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 shadow-lg space-y-4">
          <div className="flex items-center justify-between border-b border-slate-800 pb-3">
            <h3 className="text-xs font-bold text-white uppercase tracking-wider flex items-center gap-2">
              <Sliders className="w-4 h-4 text-blue-400" />
              <span>Hyperparameter Tuning</span>
            </h3>
            <span className="text-[10px] text-slate-500 font-mono">PyTorch Actor-Critic</span>
          </div>

          <div>
            <label className="block text-[11px] font-semibold text-slate-300 mb-1">Algorithm</label>
            <select
              value={algo}
              onChange={(e) => setAlgo(e.target.value)}
              className="w-full bg-slate-950 border border-slate-800 rounded-lg p-2 text-xs text-white"
            >
              <option value="ppo_cvar">PPO-CVaR (Risk-Aware Policy)</option>
              <option value="ppo">Standard PPO (Risk-Neutral Policy)</option>
            </select>
          </div>

          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-[11px] font-semibold text-slate-300 mb-1">Total Timesteps</label>
              <input
                type="number"
                step="5000"
                value={timesteps}
                onChange={(e) => setTimesteps(parseInt(e.target.value))}
                className="w-full bg-slate-950 border border-slate-800 rounded-lg p-2 text-xs text-white font-mono"
              />
            </div>

            <div>
              <label className="block text-[11px] font-semibold text-slate-300 mb-1">Learning Rate</label>
              <input
                type="number"
                step="0.0001"
                value={lr}
                onChange={(e) => setLr(parseFloat(e.target.value))}
                className="w-full bg-slate-950 border border-slate-800 rounded-lg p-2 text-xs text-white font-mono"
              />
            </div>
          </div>

          {algo === 'ppo_cvar' && (
            <div className="grid grid-cols-2 gap-3 p-3 rounded-lg bg-purple-500/10 border border-purple-500/20">
              <div>
                <label className="block text-[11px] font-semibold text-purple-300 mb-1">CVaR Beta (β)</label>
                <input
                  type="number"
                  step="0.05"
                  min="0.5"
                  max="0.99"
                  value={beta}
                  onChange={(e) => setBeta(parseFloat(e.target.value))}
                  className="w-full bg-slate-950 border border-slate-800 rounded-lg p-2 text-xs text-white font-mono"
                />
              </div>

              <div>
                <label className="block text-[11px] font-semibold text-purple-300 mb-1">Risk Weight (λ)</label>
                <input
                  type="number"
                  step="0.05"
                  min="0.0"
                  max="1.0"
                  value={lam}
                  onChange={(e) => setLam(parseFloat(e.target.value))}
                  className="w-full bg-slate-950 border border-slate-800 rounded-lg p-2 text-xs text-white font-mono"
                />
              </div>
            </div>
          )}

          {isAdmin && (
            <div className="pt-2">
              {!activeRunId ? (
                <button
                  onClick={handleStartTraining}
                  className="w-full py-2.5 bg-blue-600 hover:bg-blue-500 text-white font-semibold text-xs rounded-xl transition shadow-lg shadow-blue-600/30 flex items-center justify-center gap-2"
                >
                  <Play className="w-4 h-4 fill-current" />
                  <span>Launch Asynchronous Training</span>
                </button>
              ) : (
                <button
                  onClick={handleStopTraining}
                  className="w-full py-2.5 bg-rose-600 hover:bg-rose-500 text-white font-semibold text-xs rounded-xl transition shadow-lg shadow-rose-600/30 flex items-center justify-center gap-2"
                >
                  <Square className="w-4 h-4 fill-current" />
                  <span>Halt Active Training Run</span>
                </button>
              )}
            </div>
          )}
        </div>

        {/* Live Training Status / Live Loss Chart */}
        <div className="lg:col-span-2 bg-slate-900 border border-slate-800 rounded-xl p-5 shadow-lg flex flex-col justify-between">
          <div>
            <div className="flex items-center justify-between border-b border-slate-800 pb-3 mb-4">
              <h3 className="text-xs font-bold text-white uppercase tracking-wider flex items-center gap-2">
                <Activity className="w-4 h-4 text-emerald-400" />
                <span>Live Training Telemetry</span>
              </h3>
              <span className={`text-[10px] px-2 py-0.5 rounded font-mono font-bold uppercase ${
                activeRunId ? 'bg-blue-500/20 text-blue-400 animate-pulse' : 'bg-slate-800 text-slate-400'
              }`}>
                {activeRunId ? `TRAINING IN PROGRESS (#${activeRunId})` : 'IDLE'}
              </span>
            </div>

            {/* Live Chart */}
            <div className="h-60 mb-4">
              {chartData.length > 0 ? (
                <ResponsiveContainer width="100%" height="100%">
                  <LineChart data={chartData}>
                    <XAxis dataKey="step" stroke="#64748b" fontSize={10} />
                    <YAxis stroke="#64748b" fontSize={10} />
                    <Tooltip contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155' }} />
                    <Legend />
                    <Line type="monotone" dataKey="Reward" stroke="#3b82f6" dot={false} strokeWidth={2} />
                    <Line type="monotone" dataKey="Cost" stroke="#f59e0b" dot={false} strokeWidth={1.5} />
                    <Line type="monotone" dataKey="CVaR" stroke="#a855f7" dot={false} strokeWidth={2} />
                  </LineChart>
                </ResponsiveContainer>
              ) : (
                <div className="h-full flex items-center justify-center text-xs text-slate-500">
                  Launch training to view real-time reward and CVaR convergence curves.
                </div>
              )}
            </div>

            {/* Telemetry Stats */}
            {runStatus && (
              <div className="grid grid-cols-4 gap-2 text-xs font-mono p-3 bg-slate-950 rounded-lg border border-slate-800">
                <div>
                  <span className="text-slate-500 block text-[10px]">Steps Completed</span>
                  <span className="text-white font-bold">{runStatus.current_timesteps} / {runStatus.total_timesteps}</span>
                </div>
                <div>
                  <span className="text-slate-500 block text-[10px]">Mean Reward</span>
                  <span className="text-blue-400 font-bold">{runStatus.mean_reward}</span>
                </div>
                <div>
                  <span className="text-slate-500 block text-[10px]">Episode Cost</span>
                  <span className="text-amber-400 font-bold">{runStatus.mean_cost}</span>
                </div>
                <div>
                  <span className="text-slate-500 block text-[10px]">CVaR Cost</span>
                  <span className="text-purple-400 font-bold">{runStatus.cvar_cost}</span>
                </div>
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Model Registry History */}
      <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 shadow-xl">
        <div className="flex items-center justify-between border-b border-slate-800 pb-3 mb-4">
          <h3 className="text-xs font-bold text-white uppercase tracking-wider flex items-center gap-2">
            <History className="w-4 h-4 text-blue-400" />
            <span>Trained Model Registry & Checkpoint History</span>
          </h3>
          <span className="text-[10px] text-slate-400 font-mono">{models.length} Saved Checkpoints</span>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs font-mono">
            <thead className="bg-slate-950 border-b border-slate-800 text-slate-400 uppercase">
              <tr>
                <th className="py-2.5 px-4">Version</th>
                <th className="py-2.5 px-4">Algorithm</th>
                <th className="py-2.5 px-4">Timesteps</th>
                <th className="py-2.5 px-4">Final Mean Reward</th>
                <th className="py-2.5 px-4">Status</th>
                <th className="py-2.5 px-4">Created At</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60">
              {models.map((m) => (
                <tr key={m.id} className="hover:bg-slate-800/40">
                  <td className="py-2.5 px-4 font-bold text-white">{m.version}</td>
                  <td className="py-2.5 px-4 uppercase text-blue-400 font-semibold">{m.algorithm}</td>
                  <td className="py-2.5 px-4 text-slate-300">{m.timesteps_trained} steps</td>
                  <td className="py-2.5 px-4 text-emerald-400 font-bold">{m.mean_reward}</td>
                  <td className="py-2.5 px-4">
                    {m.is_active ? (
                      <span className="px-2 py-0.5 rounded bg-emerald-500/10 text-emerald-400 border border-emerald-500/30 text-[10px]">
                        ACTIVE
                      </span>
                    ) : (
                      <span className="text-slate-500 text-[10px]">ARCHIVED</span>
                    )}
                  </td>
                  <td className="py-2.5 px-4 text-slate-400">{m.created_at?.split('T')[0]}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
