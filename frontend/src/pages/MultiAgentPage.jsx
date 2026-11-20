import React, { useState, useEffect } from 'react';
import { api } from '../services/api';
import {
  Bot,
  Cpu,
  Briefcase,
  Layers,
  ArrowRight,
  Activity,
  CheckCircle2,
  Clock,
  Shield,
  RotateCcw,
} from 'lucide-react';

export default function MultiAgentPage() {
  const [agentData, setAgentData] = useState(null);
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchAgentData();
    const interval = setInterval(fetchAgentData, 5000);
    return () => clearInterval(interval);
  }, []);

  const fetchAgentData = async () => {
    try {
      const [statusRes, msgRes] = await Promise.all([
        api.getAgentsStatus(),
        api.getAgentMessages(),
      ]);
      setAgentData(statusRes);
      setMessages(msgRes);
    } catch (err) {
      console.error('Failed to load agent telemetry:', err);
    } finally {
      setLoading(false);
    }
  };

  const coordinator = agentData?.coordinator || {};
  const jobAgent = agentData?.job_agent || {};
  const machineAgent = agentData?.machine_agent || {};

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold text-white flex items-center gap-2">
            <Bot className="w-5 h-5 text-blue-400" />
            <span>Multi-Agent Manufacturing Architecture</span>
          </h2>
          <p className="text-xs text-slate-400 mt-1">
            Hierarchical distributed coordination: Job Agents and Machine Agents pass telemetry to Central Coordinator for policy actioning.
          </p>
        </div>

        <button
          onClick={fetchAgentData}
          className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-slate-900 border border-slate-800 text-xs text-slate-300 hover:text-white transition"
        >
          <RotateCcw className="w-3.5 h-3.5" />
          <span>Refresh Agent Bus</span>
        </button>
      </div>

      {/* 3 Logical Agents Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {/* Job Agent */}
        <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 shadow-lg relative overflow-hidden">
          <div className="flex items-center justify-between mb-4">
            <div className="flex items-center gap-2.5">
              <div className="p-2 rounded-lg bg-blue-500/10 border border-blue-500/20 text-blue-400">
                <Briefcase className="w-5 h-5" />
              </div>
              <div>
                <h3 className="font-bold text-white text-sm">Job Agent</h3>
                <span className="text-[10px] text-slate-500 font-mono">job-agent-core</span>
              </div>
            </div>
            <span className="px-2 py-0.5 rounded-full bg-emerald-500/10 text-emerald-400 text-[10px] font-bold border border-emerald-500/30">
              ACTIVE
            </span>
          </div>

          <p className="text-xs text-slate-400 mb-4 leading-relaxed">
            Continuously calculates remaining work and time-to-due urgency indices for incoming orders, ranking priority candidates for dispatch.
          </p>

          <div className="space-y-2 p-3 bg-slate-950 rounded-lg text-xs font-mono border border-slate-800">
            <div className="flex justify-between">
              <span className="text-slate-500">Monitored Jobs:</span>
              <span className="text-white font-bold">{jobAgent.registered_jobs || 20}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-slate-500">Urgency Model:</span>
              <span className="text-blue-400">RemWork / TimeLeft</span>
            </div>
            <div className="flex justify-between">
              <span className="text-slate-500">Target Recipient:</span>
              <span className="text-slate-300">Coordinator</span>
            </div>
          </div>
        </div>

        {/* Central Coordinator Agent (Middle) */}
        <div className="bg-slate-900 border border-blue-500/40 rounded-xl p-5 shadow-xl relative overflow-hidden ring-1 ring-blue-500/20">
          <div className="flex items-center justify-between mb-4">
            <div className="flex items-center gap-2.5">
              <div className="p-2 rounded-lg bg-blue-600 text-white shadow-lg shadow-blue-600/30">
                <Shield className="w-5 h-5" />
              </div>
              <div>
                <h3 className="font-bold text-white text-sm">Central Coordinator</h3>
                <span className="text-[10px] text-blue-400 font-mono">central-coordinator</span>
              </div>
            </div>
            <span className="px-2 py-0.5 rounded-full bg-blue-500/10 text-blue-400 text-[10px] font-bold border border-blue-500/30">
              ORCHESTRATOR
            </span>
          </div>

          <p className="text-xs text-slate-400 mb-4 leading-relaxed">
            Fuses state vectors, validates action masks against domain rules, requests decisions from PPO-CVaR policy, and locks allocations.
          </p>

          <div className="space-y-2 p-3 bg-slate-950 rounded-lg text-xs font-mono border border-slate-800">
            <div className="flex justify-between">
              <span className="text-slate-500">Total Decisions:</span>
              <span className="text-white font-bold">{coordinator.total_decisions || 14}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-slate-500">Active Allocations:</span>
              <span className="text-emerald-400 font-bold">{coordinator.active_allocations || 4} machines</span>
            </div>
            <div className="flex justify-between">
              <span className="text-slate-500">Conflict Checker:</span>
              <span className="text-emerald-400">Strict Non-Overlap</span>
            </div>
          </div>
        </div>

        {/* Machine Agent */}
        <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 shadow-lg relative overflow-hidden">
          <div className="flex items-center justify-between mb-4">
            <div className="flex items-center gap-2.5">
              <div className="p-2 rounded-lg bg-indigo-500/10 border border-indigo-500/20 text-indigo-400">
                <Cpu className="w-5 h-5" />
              </div>
              <div>
                <h3 className="font-bold text-white text-sm">Machine Agent</h3>
                <span className="text-[10px] text-slate-500 font-mono">machine-agent-core</span>
              </div>
            </div>
            <span className="px-2 py-0.5 rounded-full bg-emerald-500/10 text-emerald-400 text-[10px] font-bold border border-emerald-500/30">
              ACTIVE
            </span>
          </div>

          <p className="text-xs text-slate-400 mb-4 leading-relaxed">
            Tracks physical machine availability, breakdown states, maintenance windows, and operating times across the 10 workcenters.
          </p>

          <div className="space-y-2 p-3 bg-slate-950 rounded-lg text-xs font-mono border border-slate-800">
            <div className="flex justify-between">
              <span className="text-slate-500">Monitored Fleet:</span>
              <span className="text-white font-bold">{machineAgent.registered_machines || 10}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-slate-500">Health Telemetry:</span>
              <span className="text-emerald-400">Real-Time Polling</span>
            </div>
            <div className="flex justify-between">
              <span className="text-slate-500">Target Recipient:</span>
              <span className="text-slate-300">Coordinator</span>
            </div>
          </div>
        </div>
      </div>

      {/* Real-Time Inter-Agent Message Passing Bus */}
      <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 shadow-xl">
        <div className="flex items-center justify-between border-b border-slate-800 pb-3 mb-4">
          <h3 className="text-xs font-bold text-white uppercase tracking-wider flex items-center gap-2">
            <Activity className="w-4 h-4 text-blue-400" />
            <span>Agent-to-Coordinator Message Exchange Stream</span>
          </h3>
          <span className="text-[10px] text-slate-500 font-mono">WebSocket/Bus Buffered</span>
        </div>

        <div className="space-y-2.5 max-h-96 overflow-y-auto pr-1">
          {messages.length > 0 ? (
            messages.map((m, idx) => (
              <div
                key={idx}
                className="p-3 rounded-lg bg-slate-950 border border-slate-800/80 text-xs flex items-start justify-between gap-4 font-mono"
              >
                <div className="flex items-start gap-3">
                  <span className="text-blue-400 font-bold uppercase text-[11px] min-w-[120px]">
                    [{m.sender || 'AGENT'}]
                  </span>
                  <div>
                    <div className="text-slate-200 font-semibold">{m.message_type || m.type}</div>
                    <div className="text-[11px] text-slate-400 mt-0.5">
                      {typeof m.payload === 'object' ? JSON.stringify(m.payload) : String(m.payload)}
                    </div>
                  </div>
                </div>

                <div className="text-right text-[10px] text-slate-500 flex-shrink-0">
                  <div>T+{m.simulation_time || 0}h</div>
                  <div>{m.timestamp || m.created_at || 'Just now'}</div>
                </div>
              </div>
            ))
          ) : (
            <div className="text-center py-12 text-xs text-slate-500 font-mono">
              Agent communication bus initialized. Telemetry pulses logging...
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
