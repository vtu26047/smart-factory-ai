import React, { useState, useEffect } from 'react';
import { api } from '../services/api';
import {
  Briefcase,
  Cpu,
  CheckCircle2,
  Clock,
  AlertTriangle,
  Zap,
  TrendingUp,
  Activity,
  Layers,
  ArrowUpRight,
  ShieldAlert,
} from 'lucide-react';
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  PieChart,
  Pie,
  Cell,
} from 'recharts';
import InteractiveGantt from '../gantt/InteractiveGantt';

const PIE_COLORS = ['#3b82f6', '#10b981', '#f59e0b', '#ef4444'];

export default function OverviewDashboard() {
  const [summary, setSummary] = useState(null);
  const [schedule, setSchedule] = useState(null);
  const [utilData, setUtilData] = useState([]);
  const [distData, setDistData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchData();
    const interval = setInterval(fetchData, 8000);
    return () => clearInterval(interval);
  }, []);

  const fetchData = async () => {
    try {
      const [sumRes, schedRes, utilRes, distRes] = await Promise.all([
        api.getDashboardSummary(),
        api.getActiveSchedule(),
        api.getMachineUtilization(),
        api.getJobDistribution(),
      ]);
      setSummary(sumRes);
      setSchedule(schedRes);
      setUtilData(utilRes);
      setDistData(distRes);
    } catch (err) {
      console.error('Failed to load dashboard:', err);
    } finally {
      setLoading(false);
    }
  };

  if (loading && !summary) {
    return (
      <div className="flex items-center justify-center min-h-[400px]">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-500"></div>
      </div>
    );
  }

  const jobs = summary?.jobs || {};
  const machines = summary?.machines || {};
  const schedMeta = summary?.schedule || {};
  const models = summary?.models || {};

  return (
    <div className="space-y-6">
      {/* Top Banner / Headline */}
      <div className="bg-gradient-to-r from-blue-900/40 via-slate-900 to-slate-900 border border-blue-500/30 rounded-2xl p-6 relative overflow-hidden">
        <div className="relative z-10 flex flex-col md:flex-row md:items-center justify-between gap-4">
          <div>
            <div className="inline-flex items-center gap-2 px-2.5 py-1 rounded-full bg-blue-500/10 border border-blue-500/30 text-blue-400 text-xs font-semibold mb-2">
              <Zap className="w-3.5 h-3.5 text-blue-400" /> Plant Telemetry: Operational
            </div>
            <h2 className="text-xl font-bold text-white tracking-tight">Smart Factory Control Overview</h2>
            <p className="text-xs text-slate-400 mt-1 max-w-2xl">
              Real-time discrete-event scheduling engine backed by PPO with Conditional Value at Risk (CVaR).
              Minimizing makespan, machine idle times, and worst-case tail delays under stochastic disruptions.
            </p>
          </div>

          <div className="flex items-center gap-3">
            <div className="bg-slate-950/80 border border-slate-800 rounded-xl px-4 py-2.5 text-right">
              <div className="text-[10px] text-slate-400 uppercase tracking-wider font-semibold">Active Algorithm</div>
              <div className="text-sm font-bold text-blue-400 font-mono">{schedMeta.active_algorithm || 'FIFO'}</div>
            </div>
            <div className="bg-slate-950/80 border border-slate-800 rounded-xl px-4 py-2.5 text-right">
              <div className="text-[10px] text-slate-400 uppercase tracking-wider font-semibold">Current Makespan</div>
              <div className="text-sm font-bold text-emerald-400 font-mono">{schedMeta.current_makespan || 0} hrs</div>
            </div>
          </div>
        </div>
      </div>

      {/* Primary KPI Grid (10 Summary Cards) */}
      <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-5 gap-3">
        {/* Total Jobs */}
        <div className="bg-slate-900 border border-slate-800 rounded-xl p-4">
          <div className="flex items-center justify-between text-slate-400 mb-2">
            <span className="text-xs font-semibold uppercase tracking-wider">Total Jobs</span>
            <Briefcase className="w-4 h-4 text-blue-400" />
          </div>
          <div className="text-2xl font-bold text-white font-mono">{jobs.total || 0}</div>
          <div className="text-[11px] text-slate-500 mt-1">Orders in factory</div>
        </div>

        {/* Completed Jobs */}
        <div className="bg-slate-900 border border-slate-800 rounded-xl p-4">
          <div className="flex items-center justify-between text-slate-400 mb-2">
            <span className="text-xs font-semibold uppercase tracking-wider">Completed</span>
            <CheckCircle2 className="w-4 h-4 text-emerald-400" />
          </div>
          <div className="text-2xl font-bold text-emerald-400 font-mono">{jobs.completed || 0}</div>
          <div className="text-[11px] text-emerald-500/80 mt-1">Production finished</div>
        </div>

        {/* Pending Jobs */}
        <div className="bg-slate-900 border border-slate-800 rounded-xl p-4">
          <div className="flex items-center justify-between text-slate-400 mb-2">
            <span className="text-xs font-semibold uppercase tracking-wider">Pending / Queued</span>
            <Clock className="w-4 h-4 text-amber-400" />
          </div>
          <div className="text-2xl font-bold text-amber-400 font-mono">{jobs.pending || 0}</div>
          <div className="text-[11px] text-slate-500 mt-1">Awaiting machine slot</div>
        </div>

        {/* Urgent Rush Orders */}
        <div className="bg-slate-900 border border-slate-800 rounded-xl p-4">
          <div className="flex items-center justify-between text-slate-400 mb-2">
            <span className="text-xs font-semibold uppercase tracking-wider">Urgent Orders</span>
            <AlertTriangle className="w-4 h-4 text-rose-400" />
          </div>
          <div className="text-2xl font-bold text-rose-400 font-mono">{jobs.urgent || 0}</div>
          <div className="text-[11px] text-rose-500/80 mt-1">Priority level 4</div>
        </div>

        {/* On-Time Delivery Rate */}
        <div className="bg-slate-900 border border-slate-800 rounded-xl p-4">
          <div className="flex items-center justify-between text-slate-400 mb-2">
            <span className="text-xs font-semibold uppercase tracking-wider">On-Time Rate</span>
            <TrendingUp className="w-4 h-4 text-teal-400" />
          </div>
          <div className="text-2xl font-bold text-teal-400 font-mono">{jobs.on_time_rate || 95}%</div>
          <div className="text-[11px] text-teal-500/80 mt-1">Deadline compliance</div>
        </div>

        {/* Total Machines */}
        <div className="bg-slate-900 border border-slate-800 rounded-xl p-4">
          <div className="flex items-center justify-between text-slate-400 mb-2">
            <span className="text-xs font-semibold uppercase tracking-wider">Total Fleet</span>
            <Cpu className="w-4 h-4 text-indigo-400" />
          </div>
          <div className="text-2xl font-bold text-white font-mono">{machines.total || 0}</div>
          <div className="text-[11px] text-slate-500 mt-1">Workcenters online</div>
        </div>

        {/* Available Machines */}
        <div className="bg-slate-900 border border-slate-800 rounded-xl p-4">
          <div className="flex items-center justify-between text-slate-400 mb-2">
            <span className="text-xs font-semibold uppercase tracking-wider">Available</span>
            <Activity className="w-4 h-4 text-emerald-400" />
          </div>
          <div className="text-2xl font-bold text-emerald-400 font-mono">{machines.available || 0}</div>
          <div className="text-[11px] text-emerald-500/80 mt-1">Ready for dispatch</div>
        </div>

        {/* Breakdown Machines */}
        <div className="bg-slate-900 border border-slate-800 rounded-xl p-4">
          <div className="flex items-center justify-between text-slate-400 mb-2">
            <span className="text-xs font-semibold uppercase tracking-wider">Breakdowns</span>
            <ShieldAlert className="w-4 h-4 text-rose-400" />
          </div>
          <div className="text-2xl font-bold text-rose-400 font-mono">{machines.breakdown || 0}</div>
          <div className="text-[11px] text-rose-500/80 mt-1">Emergency repairs</div>
        </div>

        {/* Maintenance Machines */}
        <div className="bg-slate-900 border border-slate-800 rounded-xl p-4">
          <div className="flex items-center justify-between text-slate-400 mb-2">
            <span className="text-xs font-semibold uppercase tracking-wider">Maintenance</span>
            <Clock className="w-4 h-4 text-amber-400" />
          </div>
          <div className="text-2xl font-bold text-amber-400 font-mono">{machines.maintenance || 0}</div>
          <div className="text-[11px] text-slate-500 mt-1">Preventive servicing</div>
        </div>

        {/* Average Utilization */}
        <div className="bg-slate-900 border border-slate-800 rounded-xl p-4">
          <div className="flex items-center justify-between text-slate-400 mb-2">
            <span className="text-xs font-semibold uppercase tracking-wider">Avg Utilization</span>
            <Zap className="w-4 h-4 text-blue-400" />
          </div>
          <div className="text-2xl font-bold text-blue-400 font-mono">{machines.avg_utilization || 0}%</div>
          <div className="text-[11px] text-blue-500/80 mt-1">Active spindle time</div>
        </div>
      </div>

      {/* Live Interactive Gantt Chart Widget */}
      <div>
        <div className="flex items-center justify-between mb-3">
          <div className="flex items-center gap-2">
            <Layers className="w-5 h-5 text-blue-400" />
            <h3 className="text-sm font-bold text-white uppercase tracking-wider">Active Shop Floor Schedule</h3>
          </div>
          <a
            href="/gantt"
            className="text-xs text-blue-400 hover:text-blue-300 flex items-center gap-1 font-medium transition"
          >
            <span>Open Full Interactive View</span>
            <ArrowUpRight className="w-3.5 h-3.5" />
          </a>
        </div>
        <InteractiveGantt
          entries={schedule?.entries || []}
          activeAlgorithm={schedule?.algorithm || 'FIFO'}
        />
      </div>

      {/* Analytics Charts & Live Disruptions Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Machine Utilization Bar Chart */}
        <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 lg:col-span-2">
          <div className="flex items-center justify-between mb-4">
            <h4 className="text-xs font-bold text-white uppercase tracking-wider">Machine Utilization Benchmark (%)</h4>
            <span className="text-xs text-slate-400">Operating vs Idle Ratio</span>
          </div>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={utilData}>
                <XAxis dataKey="machine_id" stroke="#64748b" fontSize={11} />
                <YAxis stroke="#64748b" fontSize={11} domain={[0, 100]} />
                <Tooltip
                  contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', borderRadius: '8px' }}
                  itemStyle={{ color: '#60a5fa' }}
                />
                <Bar dataKey="utilization" fill="#3b82f6" radius={[4, 4, 0, 0]} name="Utilization %" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Recent Disruptions Event Stream */}
        <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 flex flex-col">
          <div className="flex items-center justify-between mb-4">
            <h4 className="text-xs font-bold text-white uppercase tracking-wider">Recent Disruption Alerts</h4>
            <span className="text-[10px] text-slate-500 font-mono">Live Stream</span>
          </div>

          <div className="space-y-3 flex-1 overflow-y-auto max-h-64 pr-1">
            {summary?.recent_events?.length > 0 ? (
              summary.recent_events.map((e) => (
                <div
                  key={e.id}
                  className="p-3 rounded-lg bg-slate-950 border border-slate-800/80 text-xs flex items-start gap-3"
                >
                  <AlertTriangle className="w-4 h-4 text-amber-400 flex-shrink-0 mt-0.5" />
                  <div className="min-w-0 flex-1">
                    <div className="font-semibold text-slate-200 truncate">{e.description}</div>
                    <div className="text-[10px] text-slate-500 mt-0.5 flex items-center justify-between font-mono">
                      <span>TYPE: {e.type?.toUpperCase()}</span>
                      <span>{e.time}</span>
                    </div>
                  </div>
                </div>
              ))
            ) : (
              <div className="text-center py-10 text-xs text-slate-500">
                No active disruption events. Shop floor operating nominally.
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
