const BASE_URL = import.meta.env.VITE_API_URL || '';

export const api = {
  getToken: () => localStorage.getItem('token'),
  setToken: (token) => localStorage.setItem('token', token),
  clearToken: () => localStorage.removeItem('token'),
  getUser: () => {
    try {
      return JSON.parse(localStorage.getItem('user'));
    } catch {
      return null;
    }
  },
  setUser: (user) => localStorage.setItem('user', JSON.stringify(user)),

  request: async (endpoint, options = {}) => {
    const token = api.getToken();
    const headers = {
      'Content-Type': 'application/json',
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...options.headers,
    };

    let url;
    if (endpoint.startsWith('http')) {
      url = endpoint;
    } else if (BASE_URL) {
      const cleanBase = BASE_URL.replace(/\/+$/, '');
      const cleanEp = endpoint.startsWith('/') ? endpoint : `/${endpoint}`;
      url = `${cleanBase}${cleanEp}`;
    } else {
      const cleanEp = endpoint.startsWith('/') ? endpoint : `/${endpoint}`;
      url = `/api${cleanEp}`;
    }

    const res = await fetch(url, {
      ...options,
      headers,
    });

    if (res.status === 401) {
      api.clearToken();
      if (!window.location.pathname.includes('/login')) {
        window.location.href = '/login';
      }
    }

    if (!res.ok) {
      const errData = await res.json().catch(() => ({ detail: res.statusText }));
      throw new Error(errData.detail || `Request failed with status ${res.status}`);
    }

    // Check content-type for CSV/binary
    const contentType = res.headers.get('content-type');
    if (contentType && contentType.includes('text/csv')) {
      return res.text();
    }

    return res.json();
  },

  // Auth
  login: (username, password) =>
    api.request('/auth/login', {
      method: 'POST',
      body: JSON.stringify({ username, password }),
    }),
  getMe: () => api.request('/auth/me'),

  // Dashboard & Analytics
  getDashboardSummary: () => api.request('/analytics/dashboard'),
  getMachineUtilization: () => api.request('/analytics/machine-utilization'),
  getJobDistribution: () => api.request('/analytics/job-distribution'),

  // Jobs
  getJobs: (params = '') => api.request(`/jobs${params}`),
  createJob: (data) => api.request('/jobs', { method: 'POST', body: JSON.stringify(data) }),
  updateJob: (id, data) => api.request(`/jobs/${id}`, { method: 'PUT', body: JSON.stringify(data) }),
  deleteJob: (id) => api.request(`/jobs/${id}`, { method: 'DELETE' }),

  // Machines
  getMachines: () => api.request('/machines'),
  createMachine: (data) => api.request('/machines', { method: 'POST', body: JSON.stringify(data) }),
  updateMachine: (id, data) => api.request(`/machines/${id}`, { method: 'PUT', body: JSON.stringify(data) }),
  deleteMachine: (id) => api.request(`/machines/${id}`, { method: 'DELETE' }),
  triggerMachineBreakdown: (id, duration) =>
    api.request(`/machines/${id}/breakdown?repair_duration=${duration}`, { method: 'POST' }),
  scheduleMaintenance: (id, startTime, duration) =>
    api.request(`/machines/${id}/maintenance?start_time=${startTime}&duration=${duration}`, { method: 'POST' }),

  // Schedule & Rescheduling
  getActiveSchedule: () => api.request('/schedule/active'),
  generateSchedule: (algorithm, numJobs = 10, numMachines = 5, seed = 42) =>
    api.request(`/schedule/generate?algorithm=${algorithm}&num_jobs=${numJobs}&num_machines=${numMachines}&seed=${seed}`, {
      method: 'POST',
    }),
  triggerReschedule: (params) => {
    const q = new URLSearchParams(params).toString();
    return api.request(`/schedule/reschedule?${q}`, { method: 'POST' });
  },

  // Multi-Agent System
  getAgentsStatus: () => api.request('/agents/status'),
  getAgentMessages: () => api.request('/agents/messages'),

  // Disruptions
  getDisruptionEvents: () => api.request('/disruptions/events'),
  injectBreakdown: (machineId, duration) =>
    api.request(`/disruptions/breakdown?machine_id=${machineId}&repair_duration=${duration}`, { method: 'POST' }),
  injectUrgentJob: (name, customer, dueDelta) =>
    api.request(`/disruptions/urgent-job?name=${encodeURIComponent(name)}&customer=${encodeURIComponent(customer)}&due_delta=${dueDelta}`, {
      method: 'POST',
    }),
  injectDelay: (jobId, opId, delayHours) =>
    api.request(`/disruptions/delay?job_id=${jobId}&operation_id=${opId}&delay_hours=${delayHours}`, { method: 'POST' }),

  // AI Training
  trainPPO: (timesteps = 15000, lr = 0.0003, batchSize = 64) =>
    api.request(`/train/ppo?total_timesteps=${timesteps}&learning_rate=${lr}&batch_size=${batchSize}`, { method: 'POST' }),
  trainPPOCVaR: (timesteps = 15000, lr = 0.0003, batchSize = 64, beta = 0.90, lam = 0.50) =>
    api.request(`/train/cvar?total_timesteps=${timesteps}&learning_rate=${lr}&batch_size=${batchSize}&beta=${beta}&lam=${lam}`, {
      method: 'POST',
    }),
  getTrainingStatus: (runId) => api.request(`/train/status/${runId}`),
  getTrainingHistory: () => api.request('/train/history'),
  getTrainedModels: () => api.request('/train/models'),
  stopTraining: (runId) => api.request(`/train/stop/${runId}`, { method: 'POST' }),

  // Benchmark Experiments
  runExperiment: (scenarios = 5, seed = 42, jobs = 10, machines = 5) =>
    api.request(`/experiments/run?num_scenarios=${scenarios}&seed=${seed}&num_jobs=${jobs}&num_machines=${machines}`, {
      method: 'POST',
    }),
  getExperiments: () => api.request('/experiments'),
  getExperimentDetail: (id) => api.request(`/experiments/${id}`),
  exportExperimentCSV: (id) => api.request(`/experiments/${id}/export/csv`),

  // Users
  getUsers: () => api.request('/users'),
  updateUserRole: (id, role) => api.request(`/users/${id}/role?role=${role}`, { method: 'PUT' }),
  deleteUser: (id) => api.request(`/users/${id}`, { method: 'DELETE' }),

  // Demo actions
  loadDemoData: () => api.request('/demo/load', { method: 'POST' }),
  resetDemoData: () => api.request('/demo/reset', { method: 'POST' }),
  runInteractiveDemoScenario: () => api.request('/demo/scenario/disruption-workflow', { method: 'POST' }),
};
