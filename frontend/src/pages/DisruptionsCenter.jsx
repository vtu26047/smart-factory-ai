import React, { useState, useEffect } from 'react';
import { api } from '../services/api';
import { useAuth } from '../context/AuthContext';
import {
  AlertOctagon,
  AlertTriangle,
  Zap,
  Wrench,
  Clock,
  Layers,
  CheckCircle2,
  Play,
  RotateCcw,
} from 'lucide-react';

export default function DisruptionsCenter() {
  const { isPlanner } = useAuth();
  const [events, setEvents] = useState([]);
  const [machines, setMachines] = useState([]);
  const [loading, setLoading] = useState(true);
  const [reschedResult, setReschedResult] = useState(null);

  // Breakdown Form
  const [bdMachine, setBdMachine] = useState('M01');
  const [bdDuration, setBdDuration] = useState('12');

  // Urgent Job Form
  const [ujName, setUjName] = useState('EMERGENCY: Turbine Rotor Replacement');
  const [ujCustomer, setUjCustomer] = useState('Siemens Gas Turbines');
  const [ujDue, setUjDue] = useState('24');

  // Processing Delay Form
  const [delayJob, setDelayJob] = useState('J001');
  const [delayOp, setDelayOp] = useState('J001-OP01');
  const [delayHours, setDelayHours] = useState('5');

  // Maintenance Form
  const [maintMachine, setMaintMachine] = useState('M02');
  const [maintDuration, setMaintDuration] = useState('8');

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    setLoading(true);
    try {
      const [evRes, mRes] = await Promise.all([api.getDisruptionEvents(), api.getMachines()]);
      setEvents(evRes);
      setMachines(mRes);
    } catch (err) {
      console.error('Failed to load disruption data:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleInjectBreakdown = async () => {
    try {
      const res = await api.injectBreakdown(bdMachine, parseFloat(bdDuration));
      setReschedResult(res.reschedule_result);
      fetchData();
    } catch (err) {
      alert('Breakdown trigger failed: ' + err.message);
    }
  };

  const handleInjectUrgentJob = async () => {
    try {
      const res = await api.injectUrgentJob(ujName, ujCustomer, parseFloat(ujDue));
      setReschedResult(res.reschedule_result);
      fetchData();
    } catch (err) {
      alert('Urgent job insertion failed: ' + err.message);
    }
  };

  const handleInjectDelay = async () => {
    try {
      await api.injectDelay(delayJob, delayOp, parseFloat(delayHours));
      fetchData();
      alert(`Delay of ${delayHours}h registered for operation ${delayOp}.`);
    } catch (err) {
      alert('Delay trigger failed: ' + err.message);
    }
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h2 className="text-xl font-bold text-white flex items-center gap-2">
          <AlertOctagon className="w-5 h-5 text-rose-400" />
          <span>Manufacturing Disruptions & Rescheduling Center</span>
        </h2>
        <p className="text-xs text-slate-400 mt-1">
          Interactive simulation of real-world factory uncertainties: machine breakdowns, rush order arrivals, and tool delays.
        </p>
      </div>

      {/* Disruption Action Cards (4 Simulators) */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        {/* Simulator A: Machine Breakdown */}
        <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 flex flex-col justify-between shadow-lg">
          <div>
            <div className="flex items-center gap-2 text-rose-400 mb-3 font-semibold text-xs uppercase tracking-wider">
              <AlertTriangle className="w-4 h-4" />
              <span>A. Machine Breakdown</span>
            </div>
            <p className="text-[11px] text-slate-400 mb-3">
              Simulates motor failure or electrical trip on an active workcenter.
            </p>

            <div className="space-y-2 mb-4">
              <div>
                <label className="block text-[10px] text-slate-400 font-mono mb-1">Target Machine</label>
                <select
                  value={bdMachine}
                  onChange={(e) => setBdMachine(e.target.value)}
                  className="w-full bg-slate-950 border border-slate-800 rounded-lg p-2 text-xs text-white"
                >
                  {machines.map((m) => (
                    <option key={m.id} value={m.machine_id}>
                      {m.machine_id} - {m.name}
                    </option>
                  ))}
                </select>
              </div>

              <div>
                <label className="block text-[10px] text-slate-400 font-mono mb-1">Repair Duration (Hours)</label>
                <input
                  type="number"
                  value={bdDuration}
                  onChange={(e) => setBdDuration(e.target.value)}
                  className="w-full bg-slate-950 border border-slate-800 rounded-lg p-2 text-xs text-white"
                />
              </div>
            </div>
          </div>

          {isPlanner && (
            <button
              onClick={handleInjectBreakdown}
              className="w-full py-2 bg-rose-600 hover:bg-rose-500 text-white font-semibold text-xs rounded-lg transition shadow-md shadow-rose-900/30"
            >
              Trigger Breakdown & Reschedule
            </button>
          )}
        </div>

        {/* Simulator B: Urgent Job Arrival */}
        <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 flex flex-col justify-between shadow-lg">
          <div>
            <div className="flex items-center gap-2 text-amber-400 mb-3 font-semibold text-xs uppercase tracking-wider">
              <Zap className="w-4 h-4" />
              <span>B. Urgent Rush Job</span>
            </div>
            <p className="text-[11px] text-slate-400 mb-3">
              Inserts a high-priority emergency order into the shop floor with strict deadline.
            </p>

            <div className="space-y-2 mb-4">
              <div>
                <label className="block text-[10px] text-slate-400 font-mono mb-1">Job Name</label>
                <input
                  type="text"
                  value={ujName}
                  onChange={(e) => setUjName(e.target.value)}
                  className="w-full bg-slate-950 border border-slate-800 rounded-lg p-2 text-xs text-white truncate"
                />
              </div>

              <div>
                <label className="block text-[10px] text-slate-400 font-mono mb-1">Due Date Window (Hours)</label>
                <input
                  type="number"
                  value={ujDue}
                  onChange={(e) => setUjDue(e.target.value)}
                  className="w-full bg-slate-950 border border-slate-800 rounded-lg p-2 text-xs text-white"
                />
              </div>
            </div>
          </div>

          {isPlanner && (
            <button
              onClick={handleInjectUrgentJob}
              className="w-full py-2 bg-amber-600 hover:bg-amber-500 text-white font-semibold text-xs rounded-lg transition shadow-md shadow-amber-900/30"
            >
              Dispatch Rush Order
            </button>
          )}
        </div>

        {/* Simulator C: Processing Delay */}
        <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 flex flex-col justify-between shadow-lg">
          <div>
            <div className="flex items-center gap-2 text-blue-400 mb-3 font-semibold text-xs uppercase tracking-wider">
              <Clock className="w-4 h-4" />
              <span>C. Processing Delay</span>
            </div>
            <p className="text-[11px] text-slate-400 mb-3">
              Increases operation duration due to material hardness or tool wear.
            </p>

            <div className="space-y-2 mb-4">
              <div>
                <label className="block text-[10px] text-slate-400 font-mono mb-1">Target Operation</label>
                <input
                  type="text"
                  value={delayOp}
                  onChange={(e) => setDelayOp(e.target.value)}
                  className="w-full bg-slate-950 border border-slate-800 rounded-lg p-2 text-xs text-white font-mono"
                />
              </div>

              <div>
                <label className="block text-[10px] text-slate-400 font-mono mb-1">Delay Delta (Hours)</label>
                <input
                  type="number"
                  value={delayHours}
                  onChange={(e) => setDelayHours(e.target.value)}
                  className="w-full bg-slate-950 border border-slate-800 rounded-lg p-2 text-xs text-white"
                />
              </div>
            </div>
          </div>

          {isPlanner && (
            <button
              onClick={handleInjectDelay}
              className="w-full py-2 bg-blue-600 hover:bg-blue-500 text-white font-semibold text-xs rounded-lg transition shadow-md shadow-blue-900/30"
            >
              Register Delay
            </button>
          )}
        </div>

        {/* Simulator D: Preventive Maintenance */}
        <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 flex flex-col justify-between shadow-lg">
          <div>
            <div className="flex items-center gap-2 text-indigo-400 mb-3 font-semibold text-xs uppercase tracking-wider">
              <Wrench className="w-4 h-4" />
              <span>D. Maintenance Window</span>
            </div>
            <p className="text-[11px] text-slate-400 mb-3">
              Schedules preventative inspection, locking workcenter from processing.
            </p>

            <div className="space-y-2 mb-4">
              <div>
                <label className="block text-[10px] text-slate-400 font-mono mb-1">Target Machine</label>
                <select
                  value={maintMachine}
                  onChange={(e) => setMaintMachine(e.target.value)}
                  className="w-full bg-slate-950 border border-slate-800 rounded-lg p-2 text-xs text-white"
                >
                  {machines.map((m) => (
                    <option key={m.id} value={m.machine_id}>
                      {m.machine_id} - {m.name}
                    </option>
                  ))}
                </select>
              </div>

              <div>
                <label className="block text-[10px] text-slate-400 font-mono mb-1">Duration (Hours)</label>
                <input
                  type="number"
                  value={maintDuration}
                  onChange={(e) => setMaintDuration(e.target.value)}
                  className="w-full bg-slate-950 border border-slate-800 rounded-lg p-2 text-xs text-white"
                />
              </div>
            </div>
          </div>

          {isPlanner && (
            <button
              onClick={async () => {
                const target = machines.find((m) => m.machine_id === maintMachine);
                if (target) {
                  await api.scheduleMaintenance(target.id, 0.0, parseFloat(maintDuration));
                  fetchData();
                  alert(`Maintenance scheduled for ${maintMachine}.`);
                }
              }}
              className="w-full py-2 bg-indigo-600 hover:bg-indigo-500 text-white font-semibold text-xs rounded-lg transition shadow-md shadow-indigo-900/30"
            >
              Lock for Maintenance
            </button>
          )}
        </div>
      </div>

      {/* Dynamic Rescheduling Impact Diff Display */}
      {reschedResult && (
        <div className="bg-slate-900 border border-blue-500/40 rounded-xl p-5 shadow-xl animate-fadeIn">
          <div className="flex items-center justify-between border-b border-slate-800 pb-3 mb-4">
            <h3 className="text-xs font-bold text-white uppercase tracking-wider flex items-center gap-2">
              <Layers className="w-4 h-4 text-blue-400" />
              <span>Rolling-Horizon Dynamic Rescheduling Audit</span>
            </h3>
            <span className="text-xs font-mono text-emerald-400 font-bold">
              Computation Time: {reschedResult.computation_time_ms} ms
            </span>
          </div>

          <div className="grid grid-cols-2 md:grid-cols-4 gap-4 font-mono text-xs">
            <div className="p-3 bg-slate-950 rounded-lg border border-slate-800">
              <span className="text-slate-500 block text-[10px]">Frozen In-Cut Ops</span>
              <span className="text-base font-bold text-white">{reschedResult.frozen_operations_count} ops</span>
            </div>

            <div className="p-3 bg-slate-950 rounded-lg border border-slate-800">
              <span className="text-slate-500 block text-[10px]">Baseline Makespan</span>
              <span className="text-base font-bold text-slate-300">{reschedResult.old_makespan} hrs</span>
            </div>

            <div className="p-3 bg-slate-950 rounded-lg border border-slate-800">
              <span className="text-slate-500 block text-[10px]">Revised Makespan</span>
              <span className="text-base font-bold text-emerald-400">{reschedResult.new_makespan} hrs</span>
            </div>

            <div className="p-3 bg-slate-950 rounded-lg border border-slate-800">
              <span className="text-slate-500 block text-[10px]">Delta Delay</span>
              <span className="text-base font-bold text-amber-400">+{reschedResult.delta_makespan} hrs</span>
            </div>
          </div>
        </div>
      )}

      {/* Chronological Event Log */}
      <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 shadow-xl">
        <div className="flex items-center justify-between border-b border-slate-800 pb-3 mb-4">
          <h3 className="text-xs font-bold text-white uppercase tracking-wider">
            Chronological Disruption Audit Trail
          </h3>
          <span className="text-[10px] text-slate-400 font-mono">{events.length} Historical Incidents</span>
        </div>

        <div className="space-y-2.5 max-h-80 overflow-y-auto pr-1">
          {events.map((e) => (
            <div
              key={e.id}
              className="p-3 rounded-lg bg-slate-950 border border-slate-800/80 text-xs flex items-center justify-between gap-4 font-mono"
            >
              <div className="flex items-center gap-3">
                <span className="text-rose-400 font-bold uppercase text-[11px] min-w-[120px]">
                  [{e.event_type}]
                </span>
                <span className="text-slate-200">{e.description}</span>
              </div>
              <div className="text-slate-500 text-[10px] flex-shrink-0">
                {e.created_at ? e.created_at.split('T')[1]?.split('.')[0] : 'Historical'}
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
