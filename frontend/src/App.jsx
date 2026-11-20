import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider, useAuth } from './context/AuthContext';
import DashboardLayout from './layouts/DashboardLayout';
import LoginPage from './pages/LoginPage';

// Pages
import OverviewDashboard from './pages/OverviewDashboard';
import JobsPage from './pages/JobsPage';
import MachinesPage from './pages/MachinesPage';
import SchedulingCenter from './pages/SchedulingCenter';
import LiveGanttPage from './pages/LiveGanttPage';
import AiEnginePage from './pages/AiEnginePage';
import MultiAgentPage from './pages/MultiAgentPage';
import DisruptionsCenter from './pages/DisruptionsCenter';
import TrainingCenter from './pages/TrainingCenter';
import ComparisonPage from './pages/ComparisonPage';
import AnalyticsPage from './pages/AnalyticsPage';
import UsersPage from './pages/UsersPage';
import SettingsPage from './pages/SettingsPage';

function ProtectedRoute({ children }) {
  const { user, loading } = useAuth();
  if (loading) {
    return (
      <div className="min-h-screen bg-slate-950 flex items-center justify-center text-blue-400">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-500"></div>
      </div>
    );
  }
  if (!user) {
    return <Navigate to="/login" replace />;
  }
  return children;
}

function AdminRoute({ children }) {
  const { isAdmin } = useAuth();
  if (!isAdmin) {
    return <Navigate to="/" replace />;
  }
  return children;
}

export default function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/login" element={<LoginPage />} />

          <Route
            path="/"
            element={
              <ProtectedRoute>
                <DashboardLayout />
              </ProtectedRoute>
            }
          >
            <Route index element={<OverviewDashboard />} />
            <Route path="jobs" element={<JobsPage />} />
            <Route path="machines" element={<MachinesPage />} />
            <Route path="scheduling" element={<SchedulingCenter />} />
            <Route path="gantt" element={<LiveGanttPage />} />
            <Route path="ai-engine" element={<AiEnginePage />} />
            <Route path="multi-agent" element={<MultiAgentPage />} />
            <Route path="disruptions" element={<DisruptionsCenter />} />
            <Route path="training" element={<TrainingCenter />} />
            <Route path="comparison" element={<ComparisonPage />} />
            <Route path="analytics" element={<AnalyticsPage />} />
            <Route
              path="users"
              element={
                <AdminRoute>
                  <UsersPage />
                </AdminRoute>
              }
            />
            <Route path="settings" element={<SettingsPage />} />
          </Route>

          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  );
}
