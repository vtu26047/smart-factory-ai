import React, { useState, useEffect } from 'react';
import { api } from '../services/api';
import {
  Sparkles,
  ShieldCheck,
  Cpu,
  Brain,
  Sliders,
  CheckCircle2,
  AlertCircle,
  Activity,
  Layers,
  Gauge,
  Percent,
} from 'lucide-react';

export default function AiEnginePage() {
  const [selectedAlgo, setSelectedAlgo] = useState('ppo_cvar');
  const [beta, setBeta] = useState(0.90);
  const [lambdaVal, setLambdaVal] = useState(0.50);
  const [simState, setSimState] = useState(null);

  useEffect(() => {
    // Generate sample decision inspection state
    setSimState({
      selectedJob: 'J001',
      selectedJobName: 'Emergency Aircraft Actuator',
      selectedOp: 'J001-OP01',
      selectedMachine: 'M01 (CNC Laser Cutting 1)',
      priority: 'Urgent (4)',
      deadline: 'T+32.0h',
      nominalProcTime: '4.0h',
      machineSpeed: '1.2x',
      adjustedProcTime: '3.33h',
      setupTime: '0.2h',
      varCost: 198.4,
      cvarCost: 245.8,
      meanCost: 172.5,
      tailWeight: 2.85,
      stateVector: [
        { label: 'Normalized Machine Availability (M01)', value: 1.0, type: 'machine' },
        { label: 'Remaining Machine Busy Window', value: 0.0, type: 'machine' },
        { label: 'Machine Historical Utilization', value: 0.62, type: 'machine' },
        { label: 'Normalized Job Waiting Time', value: 0.05, type: 'job' },
        { label: 'Remaining Operations Ratio', value: 1.0, type: 'job' },
        { label: 'Normalized Priority (Tier 4)', value: 1.0, type: 'job' },
        { label: 'Time-to-Due Proximity Index', value: 0.32, type: 'job' },
        { label: 'Precedence Predecessor Completed', value: 1.0, type: 'job' },
        { label: 'Shopfloor Outstanding Workload', value: 0.44, type: 'global' },
      ],
      rulesValidation: [
        { rule: 'Machine Eligibility & Capability Match', passed: true, note: 'Op requires cutting, M01 has cutting.' },
        { rule: 'Temporal Precedence Constraint', passed: true, note: 'Operation 1 has no preceding dependency.' },
        { rule: 'Resource Non-Overlap Constraint', passed: true, note: 'M01 has 0 active overlapping cuts.' },
        { rule: 'Arrival Feasibility Constraint', passed: true, note: 'Job arrived at T+0, current T+0.' },
        { rule: 'Maintenance/Breakdown Exemption', passed: true, note: 'M01 is not locked for repair.' },
      ],
    });
  }, [selectedAlgo, beta, lambdaVal]);

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h2 className="text-xl font-bold text-white flex items-center gap-2">
          <Brain className="w-5 h-5 text-purple-400" />
          <span>AI Scheduling Engine & Decision Explainability</span>
        </h2>
        <p className="text-xs text-slate-400 mt-1">
          Detailed transparency of Actor-Critic network input features, action validity masks, and CVaR tail risk weighting.
        </p>
      </div>

      {/* Model Mode Selector */}
      <div className="p-4 bg-slate-900 border border-slate-800 rounded-xl flex flex-wrap items-center justify-between gap-4">
        <div className="flex items-center gap-3">
          <div className="p-2 rounded-lg bg-purple-500/10 border border-purple-500/20 text-purple-400">
            <Sparkles className="w-5 h-5" />
          </div>
          <div>
            <h3 className="font-bold text-white text-sm">Policy Paradigm Configuration</h3>
            <p className="text-xs text-slate-400">Configure risk sensitivity parameters</p>
          </div>
        </div>

        <div className="flex items-center gap-4 text-xs">
          <div className="flex items-center gap-2">
            <span className="text-slate-400">Policy:</span>
            <select
              value={selectedAlgo}
              onChange={(e) => setSelectedAlgo(e.target.value)}
              className="bg-slate-950 border border-slate-800 rounded-lg p-1.5 text-white font-mono cursor-pointer"
            >
              <option value="ppo_cvar">PPO-CVaR (Risk-Sensitive)</option>
              <option value="ppo">Standard PPO (Risk-Neutral)</option>
            </select>
          </div>

          {selectedAlgo === 'ppo_cvar' && (
            <>
              <div className="flex items-center gap-2">
                <span className="text-slate-400 font-mono">Confidence (β):</span>
                <input
                  type="number"
                  step="0.05"
                  min="0.5"
                  max="0.99"
                  value={beta}
                  onChange={(e) => setBeta(parseFloat(e.target.value))}
                  className="w-16 bg-slate-950 border border-slate-800 rounded-lg p-1.5 text-white font-mono"
                />
              </div>

              <div className="flex items-center gap-2">
                <span className="text-slate-400 font-mono">Risk Weight (λ):</span>
                <input
                  type="number"
                  step="0.05"
                  min="0.0"
                  max="1.0"
                  value={lambdaVal}
                  onChange={(e) => setLambdaVal(parseFloat(e.target.value))}
                  className="w-16 bg-slate-950 border border-slate-800 rounded-lg p-1.5 text-white font-mono"
                />
              </div>
            </>
          )}
        </div>
      </div>

      {/* CVaR Risk Mechanics Dashboard (Formula & Metrics) */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <div className="bg-slate-900 border border-slate-800 rounded-xl p-4">
          <span className="text-[10px] text-slate-400 uppercase tracking-wider font-semibold block mb-1">
            Mean Episode Cost E[G]
          </span>
          <div className="text-2xl font-bold font-mono text-white">{simState?.meanCost}</div>
          <span className="text-[10px] text-slate-500 mt-1 block">Expected schedule cost</span>
        </div>

        <div className="bg-slate-900 border border-slate-800 rounded-xl p-4">
          <span className="text-[10px] text-slate-400 uppercase tracking-wider font-semibold block mb-1">
            Value at Risk (VaR_{beta})
          </span>
          <div className="text-2xl font-bold font-mono text-amber-400">{simState?.varCost}</div>
          <span className="text-[10px] text-amber-500/80 mt-1 block">{beta * 100}th cost quantile</span>
        </div>

        <div className="bg-slate-900 border border-slate-800 rounded-xl p-4">
          <span className="text-[10px] text-slate-400 uppercase tracking-wider font-semibold block mb-1">
            Conditional VaR (CVaR_{beta})
          </span>
          <div className="text-2xl font-bold font-mono text-purple-400">{simState?.cvarCost}</div>
          <span className="text-[10px] text-purple-400/80 mt-1 block">Mean worst-tail cost</span>
        </div>

        <div className="bg-slate-900 border border-slate-800 rounded-xl p-4">
          <span className="text-[10px] text-slate-400 uppercase tracking-wider font-semibold block mb-1">
            Tail Episode Multiplier (ω)
          </span>
          <div className="text-2xl font-bold font-mono text-emerald-400">{simState?.tailWeight}x</div>
          <span className="text-[10px] text-emerald-400/80 mt-1 block">Advantage gradient scaling</span>
        </div>
      </div>

      {/* Decision Metadata & State Vector Inspection */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* State Feature Vector */}
        <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 shadow-lg">
          <div className="flex items-center justify-between border-b border-slate-800 pb-3 mb-4">
            <h3 className="text-xs font-bold text-white uppercase tracking-wider flex items-center gap-2">
              <Activity className="w-4 h-4 text-blue-400" />
              <span>Input State Representation Features (s_t)</span>
            </h3>
            <span className="text-[10px] text-slate-400 font-mono">Normalized [0.0 - 1.0]</span>
          </div>

          <div className="space-y-2.5">
            {simState?.stateVector.map((feat, idx) => (
              <div key={idx} className="p-2.5 rounded-lg bg-slate-950 border border-slate-800 text-xs">
                <div className="flex justify-between items-center mb-1">
                  <span className="text-slate-300 font-medium">{feat.label}</span>
                  <span className="font-mono font-bold text-blue-400">{feat.value}</span>
                </div>
                <div className="w-full h-1.5 bg-slate-900 rounded-full overflow-hidden">
                  <div
                    style={{ width: `${feat.value * 100}%` }}
                    className="h-full bg-blue-500 rounded-full"
                  ></div>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Action Masking & Feasibility Validation Proof */}
        <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 shadow-lg flex flex-col justify-between">
          <div>
            <div className="flex items-center justify-between border-b border-slate-800 pb-3 mb-4">
              <h3 className="text-xs font-bold text-white uppercase tracking-wider flex items-center gap-2">
                <ShieldCheck className="w-4 h-4 text-emerald-400" />
                <span>Action Masking & Domain Rules Validation</span>
              </h3>
              <span className="text-[10px] px-2 py-0.5 rounded bg-emerald-500/10 text-emerald-400 font-mono font-bold">
                100% FEASIBLE
              </span>
            </div>

            <div className="space-y-3">
              {simState?.rulesValidation.map((r, idx) => (
                <div
                  key={idx}
                  className="p-3 rounded-lg bg-slate-950 border border-slate-800 text-xs flex items-start gap-3"
                >
                  <CheckCircle2 className="w-4 h-4 text-emerald-400 flex-shrink-0 mt-0.5" />
                  <div>
                    <div className="font-semibold text-white">{r.rule}</div>
                    <div className="text-[11px] text-slate-400 mt-0.5">{r.note}</div>
                  </div>
                </div>
              ))}
            </div>
          </div>

          <div className="mt-6 p-3 rounded-xl bg-purple-500/10 border border-purple-500/20 text-purple-200 text-xs leading-relaxed">
            <strong>Theoretical Guarantee:</strong> Actions violating capability, sequence precedence, or machine availability are strictly masked with logit values of <code className="font-mono bg-purple-950 px-1 py-0.5 rounded">-1e8</code>, ensuring zero assignment probability.
          </div>
        </div>
      </div>
    </div>
  );
}
