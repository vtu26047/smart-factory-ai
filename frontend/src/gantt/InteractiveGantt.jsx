import React, { useState, useMemo } from 'react';
import { ZoomIn, ZoomOut, RotateCcw, Filter, Layers, Clock, AlertTriangle, ShieldCheck } from 'lucide-react';

const PRIORITY_COLORS = {
  urgent: 'bg-rose-600 border-rose-400 text-white shadow-rose-900/40',
  high: 'bg-amber-600 border-amber-400 text-white shadow-amber-900/40',
  medium: 'bg-blue-600 border-blue-400 text-white shadow-blue-900/40',
  low: 'bg-emerald-600 border-emerald-400 text-white shadow-emerald-900/40',
  4: 'bg-rose-600 border-rose-400 text-white shadow-rose-900/40',
  3: 'bg-amber-600 border-amber-400 text-white shadow-amber-900/40',
  2: 'bg-blue-600 border-blue-400 text-white shadow-blue-900/40',
  1: 'bg-emerald-600 border-emerald-400 text-white shadow-emerald-900/40',
};

export default function InteractiveGantt({
  entries = [],
  disruptions = [],
  machines = [],
  comparisonEntries = null,
  activeAlgorithm = 'FIFO',
}) {
  const [zoomLevel, setZoomLevel] = useState(12); // pixels per unit time
  const [selectedMachine, setSelectedMachine] = useState('ALL');
  const [selectedPriority, setSelectedPriority] = useState('ALL');
  const [hoveredEntry, setHoveredEntry] = useState(null);
  const [showComparison, setShowComparison] = useState(false);

  // Determine timeline width and machine rows
  const maxTime = useMemo(() => {
    let tMax = 100;
    entries.forEach((e) => {
      if (e.end_time > tMax) tMax = e.end_time;
    });
    if (comparisonEntries) {
      comparisonEntries.forEach((e) => {
        if (e.end_time > tMax) tMax = e.end_time;
      });
    }
    return Math.ceil(tMax + 15);
  }, [entries, comparisonEntries]);

  const machineList = useMemo(() => {
    if (machines.length > 0) return machines.map((m) => m.machine_id || m.id);
    const mSet = new Set(entries.map((e) => e.machine_id));
    return Array.from(mSet).sort();
  }, [machines, entries]);

  const filteredEntries = useMemo(() => {
    return entries.filter((e) => {
      if (selectedMachine !== 'ALL' && e.machine_id !== selectedMachine) return false;
      if (selectedPriority !== 'ALL') {
        const pStr = String(e.priority).toLowerCase();
        if (pStr !== selectedPriority.toLowerCase()) return false;
      }
      return true;
    });
  }, [entries, selectedMachine, selectedPriority]);

  return (
    <div className="bg-slate-900 border border-slate-800 rounded-xl shadow-xl overflow-hidden flex flex-col">
      {/* Controls Bar */}
      <div className="p-4 border-b border-slate-800 bg-slate-900/90 flex flex-wrap items-center justify-between gap-4">
        <div className="flex items-center gap-3">
          <div className="p-2 bg-blue-500/10 border border-blue-500/20 rounded-lg text-blue-400">
            <Layers className="w-5 h-5" />
          </div>
          <div>
            <h3 className="font-semibold text-slate-100 flex items-center gap-2">
              Production Schedule Gantt
              <span className="text-xs px-2 py-0.5 rounded-full font-mono font-medium bg-blue-500/10 text-blue-400 border border-blue-500/30">
                {activeAlgorithm.toUpperCase()}
              </span>
            </h3>
            <p className="text-xs text-slate-400">
              Interactive timeline: {filteredEntries.length} operations allocated across {machineList.length} machines
            </p>
          </div>
        </div>

        {/* Filters and Zoom Buttons */}
        <div className="flex items-center flex-wrap gap-2 text-xs">
          <div className="flex items-center gap-1.5 bg-slate-950 px-2.5 py-1.5 rounded-lg border border-slate-800">
            <Filter className="w-3.5 h-3.5 text-slate-400" />
            <select
              value={selectedMachine}
              onChange={(e) => setSelectedMachine(e.target.value)}
              className="bg-transparent text-slate-300 focus:outline-none cursor-pointer"
            >
              <option value="ALL">All Machines</option>
              {machineList.map((m) => (
                <option key={m} value={m} className="bg-slate-900 text-slate-200">
                  Machine {m}
                </option>
              ))}
            </select>
          </div>

          <div className="flex items-center gap-1.5 bg-slate-950 px-2.5 py-1.5 rounded-lg border border-slate-800">
            <span className="text-slate-400">Priority:</span>
            <select
              value={selectedPriority}
              onChange={(e) => setSelectedPriority(e.target.value)}
              className="bg-transparent text-slate-300 focus:outline-none cursor-pointer"
            >
              <option value="ALL">All Priorities</option>
              <option value="urgent" className="bg-slate-900 text-rose-400">Urgent (4)</option>
              <option value="high" className="bg-slate-900 text-amber-400">High (3)</option>
              <option value="medium" className="bg-slate-900 text-blue-400">Medium (2)</option>
              <option value="low" className="bg-slate-900 text-emerald-400">Low (1)</option>
            </select>
          </div>

          {comparisonEntries && (
            <button
              onClick={() => setShowComparison(!showComparison)}
              className={`px-3 py-1.5 rounded-lg font-medium transition flex items-center gap-1.5 border ${
                showComparison
                  ? 'bg-amber-500/20 border-amber-500/40 text-amber-300'
                  : 'bg-slate-800 hover:bg-slate-700 border-slate-700 text-slate-300'
              }`}
            >
              <Layers className="w-3.5 h-3.5" />
              {showComparison ? 'Hide Comparison' : 'Compare Before/After'}
            </button>
          )}

          <div className="flex items-center bg-slate-950 rounded-lg border border-slate-800 p-0.5">
            <button
              onClick={() => setZoomLevel((z) => Math.max(6, z - 2))}
              className="p-1.5 text-slate-400 hover:text-slate-200 transition"
              title="Zoom Out"
            >
              <ZoomOut className="w-4 h-4" />
            </button>
            <span className="text-[10px] font-mono px-1.5 text-slate-500">{zoomLevel}x</span>
            <button
              onClick={() => setZoomLevel((z) => Math.min(28, z + 2))}
              className="p-1.5 text-slate-400 hover:text-slate-200 transition"
              title="Zoom In"
            >
              <ZoomIn className="w-4 h-4" />
            </button>
            <button
              onClick={() => setZoomLevel(12)}
              className="p-1.5 text-slate-400 hover:text-slate-200 transition"
              title="Reset Zoom"
            >
              <RotateCcw className="w-3.5 h-3.5" />
            </button>
          </div>
        </div>
      </div>

      {/* Legend */}
      <div className="px-4 py-2 bg-slate-950/60 border-b border-slate-800/80 flex flex-wrap items-center justify-between text-xs text-slate-400">
        <div className="flex items-center gap-4 flex-wrap">
          <span className="text-[11px] text-slate-500 font-semibold uppercase tracking-wider">Priority:</span>
          <span className="flex items-center gap-1.5">
            <span className="w-2.5 h-2.5 rounded-sm bg-rose-600"></span> Urgent (4)
          </span>
          <span className="flex items-center gap-1.5">
            <span className="w-2.5 h-2.5 rounded-sm bg-amber-600"></span> High (3)
          </span>
          <span className="flex items-center gap-1.5">
            <span className="w-2.5 h-2.5 rounded-sm bg-blue-600"></span> Medium (2)
          </span>
          <span className="flex items-center gap-1.5">
            <span className="w-2.5 h-2.5 rounded-sm bg-emerald-600"></span> Low (1)
          </span>
          <span className="flex items-center gap-1.5">
            <span className="w-2.5 h-2.5 rounded-sm bg-red-950 border border-red-700/60"></span> Breakdown
          </span>
        </div>
        <div className="text-[11px] text-slate-500 flex items-center gap-1">
          <Clock className="w-3 h-3" /> Horizontal axis = Simulation Hours
        </div>
      </div>

      {/* Main Gantt Canvas */}
      <div className="overflow-x-auto p-4 relative min-h-[360px] bg-slate-950/40">
        <div style={{ width: `${maxTime * zoomLevel + 160}px` }} className="relative select-none">
          {/* Timeline Header (Tick marks) */}
          <div className="flex border-b border-slate-800 pb-2 mb-3 pl-36 sticky top-0 bg-slate-950/80 backdrop-blur z-10">
            {Array.from({ length: Math.ceil(maxTime / 5) + 1 }).map((_, idx) => {
              const t = idx * 5;
              return (
                <div
                  key={t}
                  style={{ left: `${t * zoomLevel + 144}px` }}
                  className="absolute flex flex-col items-center"
                >
                  <span className="text-[10px] font-mono text-slate-500">T+{t}h</span>
                  <div className="w-px h-2 bg-slate-700 mt-1"></div>
                </div>
              );
            })}
          </div>

          {/* Machine Rows */}
          <div className="space-y-3 pt-2">
            {machineList.map((mId) => {
              const mEntries = filteredEntries.filter((e) => e.machine_id === mId);
              const mCompEntries = comparisonEntries ? comparisonEntries.filter((e) => e.machine_id === mId) : [];

              return (
                <div key={mId} className="flex items-center relative group">
                  {/* Machine Label Column */}
                  <div className="w-36 pr-4 flex-shrink-0 flex items-center justify-between border-r border-slate-800/80 bg-slate-900/60 px-3 py-2 rounded-l-lg border-y border-l">
                    <div>
                      <div className="font-mono text-xs font-bold text-slate-200">{mId}</div>
                      <div className="text-[10px] text-slate-400 truncate max-w-[80px]">
                        {machines.find((m) => m.machine_id === mId)?.name || 'Workcenter'}
                      </div>
                    </div>
                    <span className="w-2 h-2 rounded-full bg-emerald-500/80 shadow-[0_0_8px_rgba(16,185,129,0.5)]"></span>
                  </div>

                  {/* Machine Track */}
                  <div className="flex-1 h-12 bg-slate-900/40 border border-slate-800/70 border-l-0 rounded-r-lg relative overflow-hidden">
                    {/* Vertical Grid Lines */}
                    {Array.from({ length: Math.ceil(maxTime / 5) + 1 }).map((_, idx) => (
                      <div
                        key={idx}
                        style={{ left: `${idx * 5 * zoomLevel}px` }}
                        className="absolute top-0 bottom-0 w-px bg-slate-800/30 pointer-events-none"
                      ></div>
                    ))}

                    {/* Breakdown Periods Overlay */}
                    {disruptions
                      .filter((d) => d.machine_id === mId && d.type === 'machine_breakdown')
                      .map((d, dIdx) => {
                        const start = d.time || 15;
                        const dur = d.repair_duration || 8;
                        return (
                          <div
                            key={dIdx}
                            style={{
                              left: `${start * zoomLevel}px`,
                              width: `${dur * zoomLevel}px`,
                            }}
                            className="absolute top-0 bottom-0 bg-red-950/70 border border-red-700/80 rounded z-0 flex items-center justify-center overflow-hidden"
                            title={`Machine Breakdown: T+${start} to T+${start + dur}h`}
                          >
                            <span className="text-[9px] text-red-400 font-mono flex items-center gap-1 font-semibold">
                              <AlertTriangle className="w-3 h-3 text-red-500 animate-pulse" /> REPAIR
                            </span>
                          </div>
                        );
                      })}

                    {/* Comparison Baseline (Ghosted Blocks) */}
                    {showComparison &&
                      mCompEntries.map((ce, ceIdx) => (
                        <div
                          key={`comp-${ceIdx}`}
                          style={{
                            left: `${ce.start_time * zoomLevel}px`,
                            width: `${Math.max(16, (ce.end_time - ce.start_time) * zoomLevel)}px`,
                          }}
                          className="absolute top-1 bottom-1 border border-dashed border-amber-400/50 bg-amber-500/10 rounded z-0 pointer-events-none opacity-60"
                        ></div>
                      ))}

                    {/* Operation Schedule Blocks */}
                    {mEntries.map((op, opIdx) => {
                      const leftPos = op.start_time * zoomLevel;
                      const blockWidth = Math.max(20, (op.end_time - op.start_time) * zoomLevel);
                      const pKey = String(op.priority).toLowerCase();
                      const colorClass = PRIORITY_COLORS[pKey] || 'bg-blue-600 border-blue-400 text-white';

                      return (
                        <div
                          key={opIdx}
                          onMouseEnter={() => setHoveredEntry(op)}
                          onMouseLeave={() => setHoveredEntry(null)}
                          style={{
                            left: `${leftPos}px`,
                            width: `${blockWidth}px`,
                          }}
                          className={`absolute top-1.5 bottom-1.5 rounded-md border text-xs px-2 flex items-center justify-between cursor-pointer transition-all duration-150 shadow-md hover:scale-[1.02] hover:z-20 hover:ring-2 hover:ring-white/40 ${colorClass}`}
                        >
                          <span className="font-mono text-[11px] font-bold truncate">
                            {op.job_id}
                          </span>
                          <span className="text-[10px] font-mono opacity-80 hidden sm:inline">
                            {op.operation_id?.split('-')[1] || op.operation_id}
                          </span>
                        </div>
                      );
                    })}
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      </div>

      {/* Hover Inspection Drawer */}
      {hoveredEntry && (
        <div className="p-3 bg-slate-950 border-t border-slate-800 flex items-center justify-between text-xs text-slate-300">
          <div className="flex items-center gap-4">
            <span className="font-bold text-white flex items-center gap-1.5">
              <span className="w-2 h-2 rounded-full bg-blue-400"></span>
              {hoveredEntry.job_id} ({hoveredEntry.job_name || 'Production Job'})
            </span>
            <span>Operation: <strong className="text-slate-100">{hoveredEntry.operation_id}</strong></span>
            <span>Machine: <strong className="text-slate-100">{hoveredEntry.machine_id}</strong></span>
            <span>Duration: <strong className="font-mono text-slate-100">{hoveredEntry.processing_time}h</strong></span>
            <span>Window: <strong className="font-mono text-slate-100">T+{hoveredEntry.start_time}h → T+{hoveredEntry.end_time}h</strong></span>
          </div>
          <div className="flex items-center gap-2">
            <span className="text-slate-400">Priority:</span>
            <span className="uppercase text-[10px] font-mono font-bold px-2 py-0.5 rounded bg-slate-800 text-slate-200">
              {hoveredEntry.priority_label || hoveredEntry.priority}
            </span>
          </div>
        </div>
      )}
    </div>
  );
}
