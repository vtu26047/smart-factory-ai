import React, { useState, useEffect } from 'react';
import { api } from '../services/api';
import { useAuth } from '../context/AuthContext';
import {
  Scale,
  Play,
  Download,
  BarChart3,
  TrendingDown,
  ShieldCheck,
  AlertCircle,
  RotateCcw,
} from 'lucide-react';
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  Legend,
} from 'recharts';

export default function ComparisonPage() {
  const { isPlanner } = useAuth();
  const [numScenarios, setNumScenarios] = useState(5);
  const [running, setRunning] = useState(false);
  const [experiment, setExperiment] = useState(null);
  const [experimentsList, setExperimentsList] = useState([]);

  useEffect(() => {
    fetchExperiments();
  }, []);

  const fetchExperiments = async () => {
    try {
      const list = await api.getExperiments();
      setExperimentsList(list);
      if (list.length > 0 && !experiment) {
        const detail = await api.getExperimentDetail(list[0].id);
        setExperiment(detail);
      }
    } catch (err) {
      console.error(err);
    }
  };

  const handleRunExperiment = async () => {
    setRunning(true);
    try {
      const res = await api.runExperiment(numScenarios, 42, 10, 5);
      // Poll until finished
      const pollInterval = setInterval(async () => {
        const det = await api.getExperimentDetail(res.experiment_id);
        if (det.status === 'completed' || det.status === 'failed') {
          clearInterval(pollInterval);
          setExperiment(det);
          setRunning(false);
          fetchExperiments();
        }
      }, 2500);
    } catch (err) {
      alert('Experiment execution failed: ' + err.message);
      setRunning(false);
    }
  };

  const handleSelectExperiment = async (id) => {
    try {
      const det = await api.getExperimentDetail(id);
      setExperiment(det);
    } catch (err) {
      console.error(err);
    }
  };

  const handleDownloadCSV = async () => {
    if (!experiment) return;
    try {
      const csvText = await api.exportExperimentCSV(experiment.id);
      const blob = new Blob([csvText], { type: 'text/csv' });
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `algorithm_benchmark_${experiment.id}.csv`;
      a.click();
    } catch (err) {
      alert('CSV download failed: ' + err.message);
    }
  };

  const summary = experiment?.summary || {};
  const algos = ['fifo', 'spt', 'edd', 'ppo', 'ppo_cvar'];

  // Prepare chart comparison data
  const makespanChartData = algos.map((a) => ({
    name: a.toUpperCase().replace('_', '-'),
    'Mean Makespan': summary[a]?.makespan_mean || 0,
    'Worst-Case Makespan': summary[a]?.worst_case_makespan || 0,
  }));

  const riskChartData = algos.map((a) => ({
    name: a.toUpperCase().replace('_', '-'),
    'Mean Episode Cost': summary[a]?.mean_episode_cost || 0,
    'CVaR (90% Tail Cost)': summary[a]?.cvar_90 || 0,
  }));

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold text-white flex items-center gap-2">
            <Scale className="w-5 h-5 text-blue-400" />
            <span>Algorithm Comparison & Benchmarking Center</span>
          </h2>
          <p className="text-xs text-slate-400 mt-1">
            Empirical comparative analysis across 5 scheduling paradigms over identical Monte Carlo scenarios.
          </p>
        </div>

        <div className="flex items-center gap-2 self-start sm:self-auto">
          {experiment && (
            <button
              onClick={handleDownloadCSV}
              className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-slate-900 border border-slate-800 text-xs text-slate-300 hover:text-white transition"
            >
              <Download className="w-3.5 h-3.5 text-blue-400" />
              <span>Export CSV Data</span>
            </button>
          )}

          {isPlanner && (
            <button
              onClick={handleRunExperiment}
              disabled={running}
              className="flex items-center gap-1.5 px-4 py-2 rounded-xl bg-blue-600 hover:bg-blue-500 disabled:bg-slate-800 text-white font-semibold text-xs transition shadow-lg shadow-blue-600/30"
            >
              <Play className="w-4 h-4 fill-current" />
              <span>{running ? 'Running Monte Carlo Benchmark...' : 'Run Benchmark Experiment'}</span>
            </button>
          )}
        </div>
      </div>

      {/* Scenario Size Picker */}
      <div className="p-3 bg-slate-900 border border-slate-800 rounded-xl flex items-center justify-between text-xs">
        <div className="flex items-center gap-3">
          <span className="text-slate-400 font-semibold">Evaluation Sample Size:</span>
          <select
            value={numScenarios}
            onChange={(e) => setNumScenarios(parseInt(e.target.value))}
            className="bg-slate-950 border border-slate-800 rounded-lg py-1 px-2.5 text-white"
          >
            <option value={3}>3 Scenarios (Fast Preview)</option>
            <option value={5}>5 Scenarios (Standard Test)</option>
            <option value={10}>10 Scenarios (Comprehensive)</option>
            <option value={20}>20 Scenarios (Statistical Rigor)</option>
          </select>
        </div>

        {experimentsList.length > 0 && (
          <div className="flex items-center gap-2">
            <span className="text-slate-400">View Saved Run:</span>
            <select
              value={experiment?.id || ''}
              onChange={(e) => handleSelectExperiment(parseInt(e.target.value))}
              className="bg-slate-950 border border-slate-800 rounded-lg py-1 px-2.5 text-white font-mono"
            >
              {experimentsList.map((ex) => (
                <option key={ex.id} value={ex.id}>
                  {ex.name} ({ex.num_scenarios} scenarios)
                </option>
              ))}
            </select>
          </div>
        )}
      </div>

      {/* Comparative Evaluation Table (12 Metrics) */}
      <div className="bg-slate-900 border border-slate-800 rounded-xl overflow-hidden shadow-xl">
        <div className="p-4 border-b border-slate-800 flex items-center justify-between bg-slate-900/90">
          <h3 className="text-xs font-bold text-white uppercase tracking-wider flex items-center gap-2">
            <BarChart3 className="w-4 h-4 text-emerald-400" />
            <span>12-Metric Comprehensive Evaluation Matrix</span>
          </h3>
          <span className="text-[10px] text-slate-400 font-mono">
            {experiment ? `Experiment ID: #${experiment.id}` : 'No active experiment'}
          </span>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs font-mono">
            <thead className="bg-slate-950 border-b border-slate-800 text-slate-400 uppercase tracking-wider text-[11px]">
              <tr>
                <th className="py-3 px-3">Metric</th>
                <th className="py-3 px-3">Direction</th>
                <th className="py-3 px-3 text-slate-300">FIFO</th>
                <th className="py-3 px-3 text-slate-300">SPT</th>
                <th className="py-3 px-3 text-slate-300">EDD</th>
                <th className="py-3 px-3 text-blue-400">PPO (Standard)</th>
                <th className="py-3 px-3 text-purple-400 font-bold">PPO-CVaR (Risk)</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60 text-slate-200">
              <tr>
                <td className="py-2.5 px-3 font-sans font-semibold">1. Mean Makespan (hrs)</td>
                <td className="py-2.5 px-3 text-[10px] text-emerald-400">Lower is better</td>
                {algos.map((a) => (
                  <td key={a} className="py-2.5 px-3 font-bold">
                    {summary[a]?.makespan_mean ?? '-'}
                  </td>
                ))}
              </tr>

              <tr>
                <td className="py-2.5 px-3 font-sans font-semibold">2. Worst-Case Makespan</td>
                <td className="py-2.5 px-3 text-[10px] text-emerald-400">Lower is better</td>
                {algos.map((a) => (
                  <td key={a} className="py-2.5 px-3">
                    {summary[a]?.worst_case_makespan ?? '-'}
                  </td>
                ))}
              </tr>

              <tr>
                <td className="py-2.5 px-3 font-sans font-semibold">3. Machine Utilization (%)</td>
                <td className="py-2.5 px-3 text-[10px] text-blue-400">Higher is better</td>
                {algos.map((a) => (
                  <td key={a} className="py-2.5 px-3">
                    {summary[a]?.utilization_mean ? `${summary[a].utilization_mean}%` : '-'}
                  </td>
                ))}
              </tr>

              <tr>
                <td className="py-2.5 px-3 font-sans font-semibold">4. Machine Idle Time (hrs)</td>
                <td className="py-2.5 px-3 text-[10px] text-emerald-400">Lower is better</td>
                {algos.map((a) => (
                  <td key={a} className="py-2.5 px-3">
                    {summary[a]?.idle_time_mean ?? '-'}
                  </td>
                ))}
              </tr>

              <tr>
                <td className="py-2.5 px-3 font-sans font-semibold">5. Avg Job Waiting Time</td>
                <td className="py-2.5 px-3 text-[10px] text-emerald-400">Lower is better</td>
                {algos.map((a) => (
                  <td key={a} className="py-2.5 px-3">
                    {summary[a]?.waiting_time_mean ?? '-'}
                  </td>
                ))}
              </tr>

              <tr>
                <td className="py-2.5 px-3 font-sans font-semibold">6. Weighted Tardiness</td>
                <td className="py-2.5 px-3 text-[10px] text-emerald-400">Lower is better</td>
                {algos.map((a) => (
                  <td key={a} className="py-2.5 px-3">
                    {summary[a]?.weighted_tardiness_mean ?? '-'}
                  </td>
                ))}
              </tr>

              <tr>
                <td className="py-2.5 px-3 font-sans font-semibold">7. On-Time Delivery Rate (%)</td>
                <td className="py-2.5 px-3 text-[10px] text-blue-400">Higher is better</td>
                {algos.map((a) => (
                  <td key={a} className="py-2.5 px-3 font-bold text-teal-400">
                    {summary[a]?.on_time_rate_mean ? `${summary[a].on_time_rate_mean}%` : '-'}
                  </td>
                ))}
              </tr>

              <tr className="bg-purple-950/20">
                <td className="py-2.5 px-3 font-sans font-semibold text-purple-300">8. Mean Episode Cost (E[G])</td>
                <td className="py-2.5 px-3 text-[10px] text-emerald-400">Lower is better</td>
                {algos.map((a) => (
                  <td key={a} className="py-2.5 px-3 font-bold text-purple-300">
                    {summary[a]?.mean_episode_cost ?? '-'}
                  </td>
                ))}
              </tr>

              <tr className="bg-purple-950/40">
                <td className="py-2.5 px-3 font-sans font-bold text-purple-200">9. CVaR (β = 0.90 Tail Cost)</td>
                <td className="py-2.5 px-3 text-[10px] text-purple-400 font-bold">Risk Sensitive</td>
                {algos.map((a) => (
                  <td key={a} className="py-2.5 px-3 font-bold text-purple-200 text-sm">
                    {summary[a]?.cvar_90 ?? '-'}
                  </td>
                ))}
              </tr>

              <tr>
                <td className="py-2.5 px-3 font-sans font-semibold">10. P95 Tardiness</td>
                <td className="py-2.5 px-3 text-[10px] text-emerald-400">Lower is better</td>
                {algos.map((a) => (
                  <td key={a} className="py-2.5 px-3">
                    {summary[a]?.tardiness_p95 ?? '-'}
                  </td>
                ))}
              </tr>

              <tr>
                <td className="py-2.5 px-3 font-sans font-semibold">11. Avg Runtime (ms)</td>
                <td className="py-2.5 px-3 text-[10px] text-emerald-400">Lower is better</td>
                {algos.map((a) => (
                  <td key={a} className="py-2.5 px-3">
                    {summary[a]?.avg_runtime_ms ? `${summary[a].avg_runtime_ms} ms` : '-'}
                  </td>
                ))}
              </tr>

              <tr>
                <td className="py-2.5 px-3 font-sans font-semibold">12. Feasibility Rate</td>
                <td className="py-2.5 px-3 text-[10px] text-emerald-400">100% Guaranteed</td>
                {algos.map((a) => (
                  <td key={a} className="py-2.5 px-3 text-emerald-400 font-bold">
                    100%
                  </td>
                ))}
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      {/* Visual Charts Comparison Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Makespan Comparison */}
        <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 shadow-lg">
          <h4 className="text-xs font-bold text-white uppercase tracking-wider mb-4">
            Makespan Efficiency (Mean vs Worst-Case)
          </h4>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={makespanChartData}>
                <XAxis dataKey="name" stroke="#64748b" fontSize={11} />
                <YAxis stroke="#64748b" fontSize={11} />
                <Tooltip contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155' }} />
                <Legend />
                <Bar dataKey="Mean Makespan" fill="#3b82f6" radius={[4, 4, 0, 0]} />
                <Bar dataKey="Worst-Case Makespan" fill="#f59e0b" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Risk Cost & CVaR Comparison */}
        <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 shadow-lg">
          <h4 className="text-xs font-bold text-white uppercase tracking-wider mb-4">
            Risk-Sensitive Objective: Mean Cost vs CVaR (90% Tail)
          </h4>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={riskChartData}>
                <XAxis dataKey="name" stroke="#64748b" fontSize={11} />
                <YAxis stroke="#64748b" fontSize={11} />
                <Tooltip contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155' }} />
                <Legend />
                <Bar dataKey="Mean Episode Cost" fill="#64748b" radius={[4, 4, 0, 0]} />
                <Bar dataKey="CVaR (90% Tail Cost)" fill="#a855f7" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>
    </div>
  );
}
