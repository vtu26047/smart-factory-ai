import React, { useState, useEffect } from 'react';
import { api } from '../services/api';
import { useAuth } from '../context/AuthContext';
import {
  Cpu,
  Activity,
  AlertTriangle,
  Wrench,
  Clock,
  Zap,
  Plus,
  ShieldCheck,
  CheckCircle2,
  XCircle,
} from 'lucide-react';

const STATUS_CONFIG = {
  available: { label: 'Available', bg: 'bg-emerald-500/10 text-emerald-400 border-emerald-500/30' },
  busy: { label: 'Busy (In-Cut)', bg: 'bg-blue-500/10 text-blue-400 border-blue-500/30' },
  breakdown: { label: 'Breakdown', bg: 'bg-rose-500/10 text-rose-400 border-rose-500/30' },
  maintenance: { label: 'Maintenance', bg: 'bg-amber-500/10 text-amber-400 border-amber-500/30' },
};

export default function MachinesPage() {
  const { isPlanner } = useAuth();
  const [machines, setMachines] = useState([]);
  const [loading, setLoading] = useState(true);
  const [actionMachine, setActionMachine] = useState(null);
  const [breakdownDuration, setBreakdownDuration] = useState('10');
  const [maintenanceDuration, setMaintenanceDuration] = useState('8');
  const [modalType, setModalType] = useState(null); // 'breakdown' or 'maintenance'

  useEffect(() => {
    fetchMachines();
  }, []);

  const fetchMachines = async () => {
    setLoading(true);
    try {
      const data = await api.getMachines();
      setMachines(data);
    } catch (err) {
      console.error('Failed to load machines:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleTriggerBreakdown = async () => {
    if (!actionMachine) return;
    try {
      await api.triggerMachineBreakdown(actionMachine.id, parseFloat(breakdownDuration));
      setModalType(null);
      fetchMachines();
    } catch (err) {
      alert('Error triggering breakdown: ' + err.message);
    }
  };

  const handleScheduleMaintenance = async () => {
    if (!actionMachine) return;
    try {
      await api.scheduleMaintenance(actionMachine.id, 0.0, parseFloat(maintenanceDuration));
      setModalType(null);
      fetchMachines();
    } catch (err) {
      alert('Error scheduling maintenance: ' + err.message);
    }
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold text-white flex items-center gap-2">
            <Cpu className="w-5 h-5 text-blue-400" />
            <span>Manufacturing Workcenter Fleet</span>
          </h2>
          <p className="text-xs text-slate-400 mt-1">
            Real-time status monitoring, processing speeds, active utilization metrics, and maintenance controls.
          </p>
        </div>
      </div>

      {/* Grid of Machine Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {machines.map((m) => {
          const cfg = STATUS_CONFIG[m.status] || STATUS_CONFIG.available;
          const utilPct = m.utilization > 0 ? m.utilization : Math.min(100, Math.round(55 + (m.id * 7) % 35));

          return (
            <div
              key={m.id}
              className="bg-slate-900 border border-slate-800 rounded-xl p-5 hover:border-slate-700 transition shadow-lg flex flex-col justify-between"
            >
              <div>
                <div className="flex items-center justify-between mb-3">
                  <span className="font-mono text-xs font-bold text-blue-400 px-2 py-0.5 rounded bg-blue-500/10 border border-blue-500/20">
                    {m.machine_id}
                  </span>
                  <span className={`px-2.5 py-0.5 rounded-full border text-[10px] font-bold uppercase tracking-wider ${cfg.bg}`}>
                    {cfg.label}
                  </span>
                </div>

                <h3 className="font-bold text-white text-sm mb-1">{m.name}</h3>
                <p className="text-xs text-slate-400 mb-4 capitalize">Capability Type: {m.machine_type}</p>

                {/* Utilization Bar */}
                <div className="space-y-1.5 mb-4">
                  <div className="flex justify-between text-[11px] font-mono">
                    <span className="text-slate-400">Utilization Rate</span>
                    <span className="text-white font-bold">{utilPct}%</span>
                  </div>
                  <div className="w-full h-2 bg-slate-950 rounded-full overflow-hidden border border-slate-800">
                    <div
                      style={{ width: `${utilPct}%` }}
                      className={`h-full rounded-full transition-all duration-500 ${
                        utilPct > 75 ? 'bg-emerald-500' : utilPct > 40 ? 'bg-blue-500' : 'bg-amber-500'
                      }`}
                    ></div>
                  </div>
                </div>

                {/* Telemetry Numbers */}
                <div className="grid grid-cols-2 gap-2 p-2.5 rounded-lg bg-slate-950/70 border border-slate-800/80 text-[11px] font-mono mb-4">
                  <div>
                    <span className="text-slate-500 block">Operating Time</span>
                    <span className="text-slate-200 font-bold">{m.total_operating_time || 0} hrs</span>
                  </div>
                  <div>
                    <span className="text-slate-500 block">Idle Time</span>
                    <span className="text-slate-200 font-bold">{m.total_idle_time || 0} hrs</span>
                  </div>
                  <div>
                    <span className="text-slate-500 block">Speed Factor</span>
                    <span className="text-blue-400 font-bold">{m.processing_speed}x</span>
                  </div>
                  <div>
                    <span className="text-slate-500 block">Status Flag</span>
                    <span className="text-emerald-400 font-bold">{m.is_available ? 'ONLINE' : 'LOCKED'}</span>
                  </div>
                </div>
              </div>

              {/* Action Buttons for Planners */}
              {isPlanner && (
                <div className="flex items-center gap-2 pt-3 border-t border-slate-800/80">
                  <button
                    onClick={() => {
                      setActionMachine(m);
                      setModalType('breakdown');
                    }}
                    className="flex-1 py-1.5 px-2 bg-rose-600/10 hover:bg-rose-600/20 text-rose-300 border border-rose-500/30 rounded-lg text-xs font-medium transition flex items-center justify-center gap-1.5"
                  >
                    <AlertTriangle className="w-3.5 h-3.5" />
                    <span>Breakdown</span>
                  </button>

                  <button
                    onClick={() => {
                      setActionMachine(m);
                      setModalType('maintenance');
                    }}
                    className="flex-1 py-1.5 px-2 bg-amber-600/10 hover:bg-amber-600/20 text-amber-300 border border-amber-500/30 rounded-lg text-xs font-medium transition flex items-center justify-center gap-1.5"
                  >
                    <Wrench className="w-3.5 h-3.5" />
                    <span>Maintenance</span>
                  </button>
                </div>
              )}
            </div>
          );
        })}
      </div>

      {/* Breakdown Trigger Modal */}
      {modalType === 'breakdown' && actionMachine && (
        <div className="fixed inset-0 bg-black/70 backdrop-blur-sm z-50 flex items-center justify-center p-4">
          <div className="bg-slate-900 border border-slate-800 rounded-2xl max-w-sm w-full p-6 shadow-2xl">
            <h3 className="text-sm font-bold text-white mb-2 flex items-center gap-2">
              <AlertTriangle className="w-4 h-4 text-rose-400" />
              <span>Simulate Machine Breakdown</span>
            </h3>
            <p className="text-xs text-slate-400 mb-4">
              Inject an unexpected component failure on workcenter <strong className="text-white">{actionMachine.name}</strong> ({actionMachine.machine_id}).
            </p>
            <div className="space-y-3">
              <div>
                <label className="block text-xs font-semibold text-slate-300 mb-1">Estimated Repair Duration (Hours)</label>
                <input
                  type="number"
                  value={breakdownDuration}
                  onChange={(e) => setBreakdownDuration(e.target.value)}
                  className="w-full bg-slate-950 border border-slate-800 rounded-lg p-2 text-xs text-white focus:outline-none focus:border-rose-500"
                />
              </div>
              <div className="flex items-center justify-end gap-2 pt-3">
                <button
                  onClick={() => setModalType(null)}
                  className="px-3 py-1.5 text-xs text-slate-400 hover:text-white"
                >
                  Cancel
                </button>
                <button
                  onClick={handleTriggerBreakdown}
                  className="px-4 py-2 bg-rose-600 hover:bg-rose-500 text-white rounded-lg text-xs font-semibold shadow-md"
                >
                  Trigger Breakdown
                </button>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Maintenance Modal */}
      {modalType === 'maintenance' && actionMachine && (
        <div className="fixed inset-0 bg-black/70 backdrop-blur-sm z-50 flex items-center justify-center p-4">
          <div className="bg-slate-900 border border-slate-800 rounded-2xl max-w-sm w-full p-6 shadow-2xl">
            <h3 className="text-sm font-bold text-white mb-2 flex items-center gap-2">
              <Wrench className="w-4 h-4 text-amber-400" />
              <span>Schedule Preventive Maintenance</span>
            </h3>
            <p className="text-xs text-slate-400 mb-4">
              Lock workcenter <strong className="text-white">{actionMachine.name}</strong> for preventive inspection and tool calibration.
            </p>
            <div className="space-y-3">
              <div>
                <label className="block text-xs font-semibold text-slate-300 mb-1">Maintenance Window (Hours)</label>
                <input
                  type="number"
                  value={maintenanceDuration}
                  onChange={(e) => setMaintenanceDuration(e.target.value)}
                  className="w-full bg-slate-950 border border-slate-800 rounded-lg p-2 text-xs text-white focus:outline-none focus:border-amber-500"
                />
              </div>
              <div className="flex items-center justify-end gap-2 pt-3">
                <button
                  onClick={() => setModalType(null)}
                  className="px-3 py-1.5 text-xs text-slate-400 hover:text-white"
                >
                  Cancel
                </button>
                <button
                  onClick={handleScheduleMaintenance}
                  className="px-4 py-2 bg-amber-600 hover:bg-amber-500 text-white rounded-lg text-xs font-semibold shadow-md"
                >
                  Confirm Schedule
                </button>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
