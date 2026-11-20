import React, { useState, useEffect } from 'react';
import { api } from '../services/api';
import { useAuth } from '../context/AuthContext';
import {
  Briefcase,
  Search,
  Filter,
  Plus,
  Trash2,
  AlertCircle,
  Clock,
  Layers,
  ChevronRight,
  ShieldAlert,
} from 'lucide-react';

const PRIORITY_BADGES = {
  urgent: 'bg-rose-500/10 text-rose-400 border-rose-500/30',
  high: 'bg-amber-500/10 text-amber-400 border-amber-500/30',
  medium: 'bg-blue-500/10 text-blue-400 border-blue-500/30',
  low: 'bg-emerald-500/10 text-emerald-400 border-emerald-500/30',
};

export default function JobsPage() {
  const { isPlanner } = useAuth();
  const [jobs, setJobs] = useState([]);
  const [search, setSearch] = useState('');
  const [priorityFilter, setPriorityFilter] = useState('');
  const [statusFilter, setStatusFilter] = useState('');
  const [selectedJob, setSelectedJob] = useState(null);
  const [showAddModal, setShowAddModal] = useState(false);
  const [loading, setLoading] = useState(true);

  // New Job Form State
  const [newJobName, setNewJobName] = useState('');
  const [newCustomer, setNewCustomer] = useState('');
  const [newDue, setNewDue] = useState('60');
  const [newPriority, setNewPriority] = useState('medium');

  useEffect(() => {
    fetchJobs();
  }, [priorityFilter, statusFilter]);

  const fetchJobs = async () => {
    setLoading(true);
    try {
      let q = '?limit=100';
      if (priorityFilter) q += `&priority=${priorityFilter}`;
      if (statusFilter) q += `&status=${statusFilter}`;
      const data = await api.getJobs(q);
      setJobs(data);
      if (data.length > 0 && !selectedJob) {
        setSelectedJob(data[0]);
      }
    } catch (err) {
      console.error('Failed to load jobs:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleCreateJob = async (e) => {
    e.preventDefault();
    try {
      await api.createJob({
        name: newJobName,
        customer_name: newCustomer,
        arrival_time: 0.0,
        due_date: parseFloat(newDue),
        priority: newPriority,
        operations: [
          { name: 'Initial Cutting', sequence_number: 1, eligible_machine_types: ['cutting'], processing_time: 4.5 },
          { name: 'Drilling & Boring', sequence_number: 2, eligible_machine_types: ['drilling'], processing_time: 4.0 },
          { name: 'Surface Finishing', sequence_number: 3, eligible_machine_types: ['painting'], processing_time: 3.5 },
        ],
      });
      setShowAddModal(false);
      setNewJobName('');
      setNewCustomer('');
      fetchJobs();
    } catch (err) {
      alert('Error creating job: ' + err.message);
    }
  };

  const handleDeleteJob = async (id) => {
    if (!window.confirm('Delete this job order?')) return;
    try {
      await api.deleteJob(id);
      fetchJobs();
      if (selectedJob?.id === id) setSelectedJob(null);
    } catch (err) {
      alert('Delete failed: ' + err.message);
    }
  };

  const filtered = jobs.filter(
    (j) =>
      j.name?.toLowerCase().includes(search.toLowerCase()) ||
      j.customer_name?.toLowerCase().includes(search.toLowerCase()) ||
      j.job_id?.toLowerCase().includes(search.toLowerCase())
  );

  return (
    <div className="space-y-6">
      {/* Header Bar */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold text-white flex items-center gap-2">
            <Briefcase className="w-5 h-5 text-blue-400" />
            <span>Job Order Management</span>
          </h2>
          <p className="text-xs text-slate-400 mt-1">
            Manufacturing production routes, operation sequences, priority hierarchies and delivery deadlines.
          </p>
        </div>

        {isPlanner && (
          <button
            onClick={() => setShowAddModal(true)}
            className="flex items-center gap-2 px-4 py-2 bg-blue-600 hover:bg-blue-500 text-white rounded-xl text-xs font-semibold shadow-lg shadow-blue-600/30 transition self-start sm:self-auto"
          >
            <Plus className="w-4 h-4" />
            <span>Create Production Job</span>
          </button>
        )}
      </div>

      {/* Filter and Search Bar */}
      <div className="p-3 bg-slate-900 border border-slate-800 rounded-xl flex flex-wrap items-center justify-between gap-3">
        <div className="relative flex-1 min-w-[200px]">
          <Search className="w-4 h-4 text-slate-500 absolute left-3 top-1/2 -translate-y-1/2" />
          <input
            type="text"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Search by Job ID, name, customer..."
            className="w-full bg-slate-950 border border-slate-800 rounded-lg py-1.5 pl-9 pr-3 text-xs text-white focus:outline-none focus:border-blue-500 transition"
          />
        </div>

        <div className="flex items-center gap-2">
          <select
            value={priorityFilter}
            onChange={(e) => setPriorityFilter(e.target.value)}
            className="bg-slate-950 border border-slate-800 rounded-lg py-1.5 px-3 text-xs text-slate-300 focus:outline-none focus:border-blue-500 cursor-pointer"
          >
            <option value="">All Priorities</option>
            <option value="urgent">Urgent</option>
            <option value="high">High</option>
            <option value="medium">Medium</option>
            <option value="low">Low</option>
          </select>

          <select
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value)}
            className="bg-slate-950 border border-slate-800 rounded-lg py-1.5 px-3 text-xs text-slate-300 focus:outline-none focus:border-blue-500 cursor-pointer"
          >
            <option value="">All Statuses</option>
            <option value="pending">Pending</option>
            <option value="in_progress">In Progress</option>
            <option value="completed">Completed</option>
          </select>
        </div>
      </div>

      {/* Main Jobs Layout: Table Left, Selected Operations Chain Right */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Table View */}
        <div className="lg:col-span-2 bg-slate-900 border border-slate-800 rounded-xl overflow-hidden shadow-xl flex flex-col">
          <div className="overflow-x-auto flex-1">
            <table className="w-full text-left text-xs">
              <thead className="bg-slate-950/80 border-b border-slate-800 text-slate-400 font-semibold uppercase tracking-wider">
                <tr>
                  <th className="py-3 px-4">Job ID</th>
                  <th className="py-3 px-4">Order Name</th>
                  <th className="py-3 px-4">Priority</th>
                  <th className="py-3 px-4">Status</th>
                  <th className="py-3 px-4">Due Date</th>
                  <th className="py-3 px-4">Operations</th>
                  <th className="py-3 px-4 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/60">
                {filtered.map((j) => {
                  const isSelected = selectedJob?.id === j.id;
                  const pBadge = PRIORITY_BADGES[j.priority] || PRIORITY_BADGES.medium;

                  return (
                    <tr
                      key={j.id}
                      onClick={() => setSelectedJob(j)}
                      className={`cursor-pointer transition ${
                        isSelected ? 'bg-blue-600/10' : 'hover:bg-slate-800/50'
                      }`}
                    >
                      <td className="py-3 px-4 font-mono font-bold text-white">{j.job_id}</td>
                      <td className="py-3 px-4">
                        <div className="font-semibold text-slate-200">{j.name}</div>
                        <div className="text-[10px] text-slate-500">{j.customer_name || 'Standard Client'}</div>
                      </td>
                      <td className="py-3 px-4">
                        <span className={`px-2 py-0.5 rounded-full border text-[10px] font-mono font-bold uppercase ${pBadge}`}>
                          {j.priority}
                        </span>
                      </td>
                      <td className="py-3 px-4">
                        <span className="capitalize text-slate-300 font-medium">{j.status.replace('_', ' ')}</span>
                      </td>
                      <td className="py-3 px-4 font-mono text-slate-300">T+{j.due_date}h</td>
                      <td className="py-3 px-4 font-mono text-blue-400 font-semibold">
                        {j.operations?.length || 0} ops
                      </td>
                      <td className="py-3 px-4 text-right">
                        {isPlanner && (
                          <button
                            onClick={(e) => {
                              e.stopPropagation();
                              handleDeleteJob(j.id);
                            }}
                            className="p-1.5 text-slate-500 hover:text-rose-400 transition"
                            title="Delete Job"
                          >
                            <Trash2 className="w-3.5 h-3.5" />
                          </button>
                        )}
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        </div>

        {/* Selected Job Operations Flow */}
        <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 flex flex-col">
          {selectedJob ? (
            <div className="space-y-4">
              <div className="border-b border-slate-800 pb-3">
                <div className="flex items-center justify-between">
                  <span className="text-xs font-mono font-bold text-blue-400">{selectedJob.job_id}</span>
                  <span className={`px-2 py-0.5 rounded border text-[10px] font-bold uppercase ${PRIORITY_BADGES[selectedJob.priority]}`}>
                    {selectedJob.priority}
                  </span>
                </div>
                <h3 className="text-base font-bold text-white mt-1">{selectedJob.name}</h3>
                <p className="text-xs text-slate-400">{selectedJob.customer_name}</p>
                <div className="mt-2 text-xs flex items-center justify-between text-slate-400 font-mono">
                  <span>Arrival: T+{selectedJob.arrival_time}h</span>
                  <span>Deadline: T+{selectedJob.due_date}h</span>
                </div>
              </div>

              <div>
                <h4 className="text-xs font-bold text-slate-300 uppercase tracking-wider mb-3">
                  Sequential Processing Route
                </h4>
                <div className="space-y-2">
                  {selectedJob.operations?.map((op, idx) => (
                    <div
                      key={op.id}
                      className="p-3 bg-slate-950 border border-slate-800 rounded-lg flex items-center justify-between text-xs"
                    >
                      <div className="flex items-center gap-2">
                        <span className="w-5 h-5 rounded-full bg-blue-600/20 border border-blue-500/40 text-blue-300 flex items-center justify-center font-mono font-bold text-[10px]">
                          {op.sequence_number}
                        </span>
                        <div>
                          <div className="font-semibold text-white">{op.name}</div>
                          <div className="text-[10px] text-slate-500 font-mono">
                            Type: {op.eligible_machine_types?.join(', ') || 'Any'}
                          </div>
                        </div>
                      </div>
                      <div className="text-right font-mono">
                        <div className="text-slate-200">{op.processing_time} hrs</div>
                        <div className="text-[10px] text-slate-500 capitalize">{op.status}</div>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          ) : (
            <div className="text-center py-20 text-xs text-slate-500">
              Select a job from the table to inspect operation precedence and route details.
            </div>
          )}
        </div>
      </div>

      {/* Add Job Modal */}
      {showAddModal && (
        <div className="fixed inset-0 bg-black/70 backdrop-blur-sm z-50 flex items-center justify-center p-4">
          <div className="bg-slate-900 border border-slate-800 rounded-2xl max-w-md w-full p-6 shadow-2xl">
            <h3 className="text-base font-bold text-white mb-4">Create Production Job Order</h3>
            <form onSubmit={handleCreateJob} className="space-y-3">
              <div>
                <label className="block text-xs font-semibold text-slate-300 mb-1">Job / Product Name</label>
                <input
                  type="text"
                  required
                  value={newJobName}
                  onChange={(e) => setNewJobName(e.target.value)}
                  placeholder="e.g. Engine Block Machining"
                  className="w-full bg-slate-950 border border-slate-800 rounded-lg p-2 text-xs text-white focus:outline-none focus:border-blue-500"
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-300 mb-1">Customer / Client</label>
                <input
                  type="text"
                  value={newCustomer}
                  onChange={(e) => setNewCustomer(e.target.value)}
                  placeholder="e.g. Caterpillar Heavy"
                  className="w-full bg-slate-950 border border-slate-800 rounded-lg p-2 text-xs text-white focus:outline-none focus:border-blue-500"
                />
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-xs font-semibold text-slate-300 mb-1">Due Date (T+Hours)</label>
                  <input
                    type="number"
                    required
                    value={newDue}
                    onChange={(e) => setNewDue(e.target.value)}
                    className="w-full bg-slate-950 border border-slate-800 rounded-lg p-2 text-xs text-white focus:outline-none focus:border-blue-500"
                  />
                </div>

                <div>
                  <label className="block text-xs font-semibold text-slate-300 mb-1">Priority</label>
                  <select
                    value={newPriority}
                    onChange={(e) => setNewPriority(e.target.value)}
                    className="w-full bg-slate-950 border border-slate-800 rounded-lg p-2 text-xs text-slate-200 focus:outline-none focus:border-blue-500"
                  >
                    <option value="urgent">Urgent (4)</option>
                    <option value="high">High (3)</option>
                    <option value="medium">Medium (2)</option>
                    <option value="low">Low (1)</option>
                  </select>
                </div>
              </div>

              <div className="p-2.5 rounded-lg bg-blue-500/10 border border-blue-500/20 text-blue-300 text-[11px] mt-2">
                Standard 3-operation manufacturing route (Cutting → Drilling → Painting) will be automatically assigned.
              </div>

              <div className="flex items-center justify-end gap-2 pt-4">
                <button
                  type="button"
                  onClick={() => setShowAddModal(false)}
                  className="px-3 py-1.5 text-xs text-slate-400 hover:text-white"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="px-4 py-2 bg-blue-600 hover:bg-blue-500 text-white rounded-lg text-xs font-semibold shadow-md"
                >
                  Dispatch to Shop Floor
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
