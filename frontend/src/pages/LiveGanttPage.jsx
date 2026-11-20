import React, { useState, useEffect } from 'react';
import { api } from '../services/api';
import { GanttChartSquare, RotateCcw, AlertTriangle, Layers, Clock } from 'lucide-react';
import InteractiveGantt from '../gantt/InteractiveGantt';

export default function LiveGanttPage() {
  const [schedule, setSchedule] = useState(null);
  const [machines, setMachines] = useState([]);
  const [disruptions, setDisruptions] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    setLoading(true);
    try {
      const [schedRes, machRes, disRes] = await Promise.all([
        api.getActiveSchedule(),
        api.getMachines(),
        api.getDisruptionEvents(),
      ]);
      setSchedule(schedRes);
      setMachines(machRes);
      setDisruptions(disRes);
    } catch (err) {
      console.error('Failed to load Gantt data:', err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold text-white flex items-center gap-2">
            <GanttChartSquare className="w-5 h-5 text-blue-400" />
            <span>Live Interactive Gantt Chart</span>
          </h2>
          <p className="text-xs text-slate-400 mt-1">
            Real-time visual schedule inspection: Machine workcenter tracks, operation windows, priority codes, and disruption periods.
          </p>
        </div>

        <button
          onClick={fetchData}
          className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-slate-900 border border-slate-800 text-xs text-slate-300 hover:text-white hover:bg-slate-800 transition self-start sm:self-auto"
        >
          <RotateCcw className="w-3.5 h-3.5" />
          <span>Refresh Chart</span>
        </button>
      </div>

      {/* Gantt Component */}
      <InteractiveGantt
        entries={schedule?.entries || []}
        machines={machines}
        disruptions={disruptions}
        activeAlgorithm={schedule?.algorithm || 'FIFO'}
      />
    </div>
  );
}
