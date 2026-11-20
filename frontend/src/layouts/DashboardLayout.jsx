import React, { useState } from 'react';
import { NavLink, Outlet, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { api } from '../services/api';
import {
  LayoutDashboard,
  Briefcase,
  Cpu,
  CalendarDays,
  GanttChartSquare,
  Sparkles,
  Bot,
  AlertOctagon,
  GraduationCap,
  Scale,
  BarChart3,
  Users,
  Settings,
  LogOut,
  Database,
  RotateCcw,
  Activity,
  Shield,
  Menu,
  X,
  Zap,
} from 'lucide-react';

const NAV_ITEMS = [
  { name: 'Overview Dashboard', path: '/', icon: LayoutDashboard },
  { name: 'Jobs Management', path: '/jobs', icon: Briefcase },
  { name: 'Machines Management', path: '/machines', icon: Cpu },
  { name: 'Scheduling Center', path: '/scheduling', icon: CalendarDays },
  { name: 'Live Gantt Chart', path: '/gantt', icon: GanttChartSquare },
  { name: 'AI Scheduling Engine', path: '/ai-engine', icon: Sparkles },
  { name: 'Multi-Agent Simulation', path: '/multi-agent', icon: Bot },
  { name: 'Disruptions Center', path: '/disruptions', icon: AlertOctagon },
  { name: 'Training Center', path: '/training', icon: GraduationCap },
  { name: 'Algorithm Comparison', path: '/comparison', icon: Scale },
  { name: 'Analytics and Reports', path: '/analytics', icon: BarChart3 },
  { name: 'User Management', path: '/users', icon: Users, adminOnly: true },
  { name: 'Settings', path: '/settings', icon: Settings },
];

export default function DashboardLayout() {
  const { user, role, isAdmin, logout } = useAuth();
  const navigate = useNavigate();
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const [loadingDemo, setLoadingDemo] = useState(false);
  const [demoBanner, setDemoBanner] = useState('');

  const handleLoadDemo = async () => {
    setLoadingDemo(true);
    try {
      await api.loadDemoData();
      setDemoBanner('Demo factory data successfully loaded.');
      setTimeout(() => setDemoBanner(''), 4000);
      window.location.reload();
    } catch (err) {
      alert('Failed to load demo: ' + err.message);
    } finally {
      setLoadingDemo(false);
    }
  };

  const handleResetDemo = async () => {
    if (!window.confirm('Reset all jobs, machines and schedules to default factory state?')) return;
    setLoadingDemo(true);
    try {
      await api.resetDemoData();
      setDemoBanner('Factory reset to clean baseline.');
      setTimeout(() => setDemoBanner(''), 4000);
      window.location.reload();
    } catch (err) {
      alert('Failed to reset demo: ' + err.message);
    } finally {
      setLoadingDemo(false);
    }
  };

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  return (
    <div className="min-h-screen flex bg-slate-950 text-slate-100 font-sans">
      {/* Sidebar Desktop */}
      <aside className="w-64 border-r border-slate-800/80 bg-slate-900/95 flex flex-col fixed inset-y-0 z-30 hidden md:flex">
        {/* Brand Header */}
        <div className="p-4 border-b border-slate-800">
          <div className="flex items-center gap-3">
            <div className="p-2 rounded-xl bg-blue-600 text-white shadow-lg shadow-blue-500/30">
              <Cpu className="w-6 h-6 animate-pulse" />
            </div>
            <div>
              <h1 className="font-bold tracking-tight text-base text-white">SMART FACTORY AI</h1>
              <p className="text-[10px] text-blue-400 font-medium tracking-wide">PPO-CVaR SCHEDULER</p>
            </div>
          </div>
        </div>

        {/* Navigation Items */}
        <nav className="flex-1 overflow-y-auto p-3 space-y-1">
          {NAV_ITEMS.map((item) => {
            if (item.adminOnly && !isAdmin) return null;
            const Icon = item.icon;
            return (
              <NavLink
                key={item.path}
                to={item.path}
                end={item.path === '/'}
                className={({ isActive }) =>
                  `flex items-center gap-3 px-3 py-2 rounded-lg text-xs font-medium transition-all ${
                    isActive
                      ? 'bg-blue-600 text-white shadow-md shadow-blue-600/30 font-semibold'
                      : 'text-slate-400 hover:text-slate-100 hover:bg-slate-800/70'
                  }`
                }
              >
                <Icon className="w-4 h-4 flex-shrink-0" />
                <span className="truncate">{item.name}</span>
              </NavLink>
            );
          })}
        </nav>

        {/* Quick Demo Controls */}
        <div className="p-3 border-t border-slate-800/80 bg-slate-950/40 space-y-2">
          <button
            onClick={handleLoadDemo}
            disabled={loadingDemo}
            className="w-full flex items-center justify-center gap-2 py-2 px-3 rounded-lg text-xs font-medium bg-blue-600/20 hover:bg-blue-600/30 text-blue-300 border border-blue-500/30 transition"
          >
            <Database className="w-3.5 h-3.5" />
            {loadingDemo ? 'Loading...' : 'LOAD DEMO DATA'}
          </button>
          <button
            onClick={handleResetDemo}
            disabled={loadingDemo}
            className="w-full flex items-center justify-center gap-2 py-1.5 px-3 rounded-lg text-[11px] font-medium text-slate-400 hover:text-slate-200 hover:bg-slate-800/50 transition"
          >
            <RotateCcw className="w-3 h-3" />
            Reset Demo Environment
          </button>
        </div>

        {/* User Card */}
        <div className="p-3 border-t border-slate-800 flex items-center justify-between bg-slate-900">
          <div className="flex items-center gap-2 min-w-0">
            <div className="w-8 h-8 rounded-full bg-slate-800 border border-slate-700 flex items-center justify-center text-xs font-bold text-blue-400">
              {user?.username?.substring(0, 2).toUpperCase() || 'OP'}
            </div>
            <div className="min-w-0">
              <div className="text-xs font-semibold text-slate-200 truncate">{user?.username || 'Operator'}</div>
              <div className="text-[10px] text-blue-400 font-mono uppercase tracking-wider">{role}</div>
            </div>
          </div>
          <button
            onClick={handleLogout}
            className="p-1.5 text-slate-400 hover:text-rose-400 hover:bg-slate-800 rounded-lg transition"
            title="Sign Out"
          >
            <LogOut className="w-4 h-4" />
          </button>
        </div>
      </aside>

      {/* Main Content Area */}
      <div className="flex-1 md:pl-64 flex flex-col min-w-0">
        {/* Top Header */}
        <header className="h-16 border-b border-slate-800 bg-slate-900/80 backdrop-blur sticky top-0 z-20 flex items-center justify-between px-4 sm:px-6">
          <div className="flex items-center gap-3">
            <button
              onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
              className="p-2 text-slate-400 hover:text-white md:hidden"
            >
              {mobileMenuOpen ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
            </button>
            <div className="hidden sm:block">
              <h2 className="text-sm font-semibold text-slate-200">
                Risk-Aware Intelligent Manufacturing Scheduling System
              </h2>
              <p className="text-[11px] text-slate-400">
                Proximal Policy Optimization with CVaR Objective (Tail-Weighting Risk Engine)
              </p>
            </div>
          </div>

          {/* Right Header Status Badges */}
          <div className="flex items-center gap-3">
            <div className="hidden lg:flex items-center gap-2 px-2.5 py-1 rounded-full bg-emerald-500/10 border border-emerald-500/30 text-emerald-400 text-xs">
              <span className="w-2 h-2 rounded-full bg-emerald-400 animate-ping"></span>
              <Activity className="w-3.5 h-3.5" />
              <span>Multi-Agent Swarm Live</span>
            </div>

            <div className="flex items-center gap-2 px-2.5 py-1 rounded-full bg-blue-500/10 border border-blue-500/30 text-blue-400 text-xs font-mono">
              <Shield className="w-3.5 h-3.5" />
              <span>ROLE: {role.toUpperCase()}</span>
            </div>
          </div>
        </header>

        {/* Notification Banner */}
        {demoBanner && (
          <div className="bg-blue-600/20 border-b border-blue-500/30 px-6 py-2.5 text-xs text-blue-200 flex items-center justify-between animate-fadeIn">
            <span>{demoBanner}</span>
            <button onClick={() => setDemoBanner('')} className="text-blue-300 hover:text-white">✕</button>
          </div>
        )}

        {/* Page Content */}
        <main className="flex-1 p-4 sm:p-6 lg:p-8 max-w-7xl mx-auto w-full">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
