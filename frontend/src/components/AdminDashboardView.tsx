import React, { useState, useEffect, useCallback } from 'react';
import { api } from '../services/api';
import type {
  AdminOverviewStats,
  AdminUsersResponse,
  AdminUserScansResponse,
  RiskTier,
} from '../types/scan';
import {
  Users,
  ScanLine,
  Mail,
  MessageSquare,
  PhoneCall,
  QrCode,
  AlertTriangle,
  AlertCircle,
  CheckCircle2,
  Search,
  ArrowLeft,
  RefreshCw,
  ChevronLeft,
  ChevronRight,
  ShieldAlert,
  Loader2,
  Lock,
  Layers,
  ShieldCheck
} from 'lucide-react';

export const AdminDashboardView: React.FC = () => {
  const [activeTab, setActiveTab] = useState<'overview' | 'users' | 'user_scans'>('overview');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // Overview data
  const [overview, setOverview] = useState<AdminOverviewStats | null>(null);

  // Users data
  const [usersResponse, setUsersResponse] = useState<AdminUsersResponse | null>(null);
  const [userSearch, setUserSearch] = useState('');
  const [userRoleFilter, setUserRoleFilter] = useState<'all' | 'admin' | 'analyst'>('all');
  const [userPage, setUserPage] = useState(1);
  const userPageSize = 10;
  const [loadingUsers, setLoadingUsers] = useState(false);

  // Selected User Scans data
  const [selectedUserId, setSelectedUserId] = useState<string | null>(null);
  const [userScansResponse, setUserScansResponse] = useState<AdminUserScansResponse | null>(null);
  const [scanChannelFilter, setScanChannelFilter] = useState<string>('all');
  const [scanRiskFilter, setScanRiskFilter] = useState<string>('all');
  const [scanSearch, setScanSearch] = useState<string>('');
  const [scanPage, setScanPage] = useState(1);
  const scanPageSize = 10;
  const [loadingScans, setLoadingScans] = useState(false);

  // Safe date formatting helpers
  const formatDate = (dateStr?: string | null): string => {
    if (!dateStr) return 'N/A';
    try {
      const clean = String(dateStr).replace(' UTC', 'Z').replace(' ', 'T');
      const d = new Date(clean);
      if (isNaN(d.getTime())) {
        return dateStr.split('T')[0] || dateStr;
      }
      return d.toLocaleDateString(undefined, { year: 'numeric', month: 'short', day: 'numeric' });
    } catch {
      return String(dateStr);
    }
  };

  const formatDateTime = (dateStr?: string | null): string => {
    if (!dateStr) return 'N/A';
    try {
      const clean = String(dateStr).replace(' UTC', 'Z').replace(' ', 'T');
      const d = new Date(clean);
      if (isNaN(d.getTime())) return dateStr;
      return d.toLocaleString(undefined, { dateStyle: 'short', timeStyle: 'short' });
    } catch {
      return String(dateStr);
    }
  };

  // ── Load Overview ─────────────────────────────────────────────
  const loadOverview = useCallback(async () => {
    try {
      setLoading(true);
      setError(null);
      const data = await api.getAdminOverview();
      setOverview(data);
    } catch (err: any) {
      console.error('Failed to load admin overview:', err);
      setError(err.message || 'Unauthorized: Administrator access required.');
    } finally {
      setLoading(false);
    }
  }, []);

  // ── Load Users ────────────────────────────────────────────────
  const loadUsers = useCallback(async (page: number, search: string, role?: string) => {
    try {
      setLoadingUsers(true);
      setError(null);
      const data = await api.getAdminUsers({
        page,
        page_size: userPageSize,
        search: search.trim() || undefined,
        role: role !== 'all' ? role : undefined,
      });
      setUsersResponse(data);
    } catch (err: any) {
      console.error('Failed to load users:', err);
      setError(err.message || 'Failed to fetch user directory.');
    } finally {
      setLoadingUsers(false);
    }
  }, []);

  // ── Load User Scans ───────────────────────────────────────────
  const loadUserScans = useCallback(
    async (userId: string, page: number, channel: string, riskTier: string, search: string) => {
      try {
        setLoadingScans(true);
        setError(null);
        const data = await api.getAdminUserScans(userId, {
          page,
          page_size: scanPageSize,
          channel: channel !== 'all' ? channel : undefined,
          risk_tier: riskTier !== 'all' ? riskTier : undefined,
          search: search.trim() || undefined,
        });
        setUserScansResponse(data);
      } catch (err: any) {
        console.error('Failed to load user scans:', err);
        setError(err.message || 'Failed to fetch user scan records.');
      } finally {
        setLoadingScans(false);
      }
    },
    []
  );

  // Initial load: Preload BOTH overview and users directory so tabs load instantly
  useEffect(() => {
    loadOverview();
    loadUsers(1, '', 'all');
  }, [loadOverview, loadUsers]);

  // Reload users when user directory filters change
  useEffect(() => {
    if (activeTab === 'users') {
      loadUsers(userPage, userSearch, userRoleFilter);
    }
  }, [activeTab, userPage, userSearch, userRoleFilter, loadUsers]);

  // Load specific user's scans when user is selected
  useEffect(() => {
    if (activeTab === 'user_scans' && selectedUserId) {
      loadUserScans(selectedUserId, scanPage, scanChannelFilter, scanRiskFilter, scanSearch);
    }
  }, [activeTab, selectedUserId, scanPage, scanChannelFilter, scanRiskFilter, scanSearch, loadUserScans]);

  const handleSelectUser = (userId: string) => {
    setSelectedUserId(userId);
    setScanPage(1);
    setScanChannelFilter('all');
    setScanRiskFilter('all');
    setScanSearch('');
    setActiveTab('user_scans');
    loadUserScans(userId, 1, 'all', 'all', '');
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  const getChannelIcon = (channel: string) => {
    switch (channel.toLowerCase()) {
      case 'email':
        return <Mail className="w-3.5 h-3.5 text-blue-600" />;
      case 'sms':
        return <MessageSquare className="w-3.5 h-3.5 text-cyan-600" />;
      case 'whatsapp':
        return <PhoneCall className="w-3.5 h-3.5 text-emerald-600" />;
      case 'qr':
        return <QrCode className="w-3.5 h-3.5 text-amber-600" />;
      default:
        return <ScanLine className="w-3.5 h-3.5 text-slate-500" />;
    }
  };

  const getRiskBadge = (tier: RiskTier | string) => {
    switch (tier) {
      case 'Critical':
        return 'bg-rose-50 text-rose-700 border-rose-200';
      case 'High':
        return 'bg-orange-50 text-orange-700 border-orange-200';
      case 'Medium':
        return 'bg-amber-50 text-amber-700 border-amber-200';
      case 'Low':
      default:
        return 'bg-emerald-50 text-emerald-700 border-emerald-200';
    }
  };

  // Real-time client-side filter fallback ensuring instant feedback
  const filteredUsers = (usersResponse?.users || []).filter((u) => {
    if (userRoleFilter !== 'all') {
      const r = (u.user_role || 'analyst').toLowerCase();
      if (r !== userRoleFilter.toLowerCase()) return false;
    }
    if (userSearch.trim()) {
      const q = userSearch.toLowerCase().trim();
      const matchName = (u.display_name || '').toLowerCase().includes(q);
      const matchEmail = (u.email || '').toLowerCase().includes(q);
      const matchId = (u.id || '').toLowerCase().includes(q);
      if (!matchName && !matchEmail && !matchId) return false;
    }
    return true;
  });

  // Resolve user metadata immediately from directory or recent activity if scan response is pending
  const selectedUserObj =
    userScansResponse?.user ||
    usersResponse?.users.find((u) => u.id === selectedUserId) ||
    (() => {
      const match = overview?.recent_activity.find((a) => a.user_id === selectedUserId);
      if (match) {
        return {
          id: match.user_id,
          display_name: match.user_name,
          email: match.user_email,
          user_role: 'analyst',
          created_at: match.created_at,
        };
      }
      return null;
    })();

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-6">
      
      {/* ─── 1. Header Banner ─── */}
      <div className="bg-white border border-slate-200 rounded-3xl p-6 sm:p-7 shadow-card flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div className="flex items-start space-x-4">
          <div className="w-12 h-12 rounded-2xl bg-gradient-to-tr from-slate-900 to-blue-900 flex items-center justify-center text-white shadow-md shadow-slate-900/10 shrink-0">
            <Lock className="w-6 h-6 text-blue-400" />
          </div>
          <div>
            <div className="flex items-center space-x-2.5">
              <h1 className="text-xl sm:text-2xl font-black text-slate-900 tracking-tight font-heading">
                Security Admin Console
              </h1>
              <span className="inline-flex items-center px-2 py-0.5 rounded-full text-[10px] font-bold bg-blue-50 text-blue-700 border border-blue-200 uppercase tracking-wider font-mono">
                Administrator
              </span>
            </div>
            <p className="text-xs text-slate-500 mt-1 max-w-xl">
              Enterprise threat monitoring, registered user directory, and individual forensic scan inspection.
            </p>
          </div>
        </div>

        <button
          onClick={() => {
            if (activeTab === 'overview') loadOverview();
            else if (activeTab === 'users') loadUsers(userPage, userSearch, userRoleFilter);
            else if (activeTab === 'user_scans' && selectedUserId)
              loadUserScans(selectedUserId, scanPage, scanChannelFilter, scanRiskFilter, scanSearch);
          }}
          className="inline-flex items-center space-x-1.5 px-3 py-1.5 text-xs font-semibold text-slate-700 hover:text-blue-600 bg-slate-50 hover:bg-blue-50 border border-slate-200 rounded-xl transition-all self-start md:self-auto"
        >
          <RefreshCw className={`w-3.5 h-3.5 ${loading || loadingUsers || loadingScans ? 'animate-spin text-blue-600' : ''}`} />
          <span>Refresh</span>
        </button>
      </div>

      {/* ─── 2. Prominent Tab Navigation Bar ─── */}
      <div className="flex items-center space-x-2 bg-slate-100/90 p-1.5 rounded-2xl border border-slate-200 shadow-inner">
        <button
          onClick={() => setActiveTab('overview')}
          className={`flex items-center space-x-2 px-4 py-2 rounded-xl text-xs font-bold transition-all ${
            activeTab === 'overview'
              ? 'bg-white text-blue-600 shadow-sm border border-slate-200'
              : 'text-slate-600 hover:text-slate-900 hover:bg-slate-200/60'
          }`}
        >
          <Layers className="w-4 h-4" />
          <span>Overview &amp; Metrics</span>
        </button>

        <button
          onClick={() => setActiveTab('users')}
          className={`flex items-center space-x-2 px-4 py-2 rounded-xl text-xs font-bold transition-all ${
            activeTab === 'users'
              ? 'bg-white text-blue-600 shadow-sm border border-slate-200'
              : 'text-slate-600 hover:text-slate-900 hover:bg-slate-200/60'
          }`}
        >
          <Users className="w-4 h-4" />
          <span>Users Directory</span>
          {usersResponse?.total !== undefined && (
            <span className={`px-2 py-0.2 rounded-full text-[10px] font-mono ${
              activeTab === 'users' ? 'bg-blue-50 text-blue-700 border border-blue-200' : 'bg-slate-200 text-slate-700'
            }`}>
              {usersResponse.total}
            </span>
          )}
        </button>

        {selectedUserId && (
          <button
            onClick={() => setActiveTab('user_scans')}
            className={`flex items-center space-x-2 px-4 py-2 rounded-xl text-xs font-bold transition-all ${
              activeTab === 'user_scans'
                ? 'bg-white text-blue-600 shadow-sm border border-slate-200'
                : 'text-slate-600 hover:text-slate-900 hover:bg-slate-200/60'
            }`}
          >
            <ScanLine className="w-4 h-4" />
            <span>User Scans Forensics</span>
            {userScansResponse?.user && (
              <span className={`px-2 py-0.2 rounded-full text-[10px] font-mono truncate max-w-[120px] ${
                activeTab === 'user_scans' ? 'bg-blue-50 text-blue-700 border border-blue-200' : 'bg-slate-200 text-slate-700'
              }`}>
                {userScansResponse.user.display_name} ({userScansResponse.total})
              </span>
            )}
          </button>
        )}
      </div>

      {/* ─── Error Notice ─── */}
      {error && (
        <div className="bg-rose-50 border border-rose-200 rounded-2xl p-4 flex items-start justify-between text-xs text-rose-700 animate-in fade-in">
          <div className="flex items-start space-x-3">
            <AlertCircle className="w-5 h-5 text-rose-600 mt-0.5 shrink-0" />
            <div>
              <p className="font-bold">Notice</p>
              <p className="mt-0.5">{error}</p>
            </div>
          </div>
          <button
            onClick={() => {
              setError(null);
              if (activeTab === 'overview') loadOverview();
              else if (activeTab === 'users') loadUsers(userPage, userSearch, userRoleFilter);
              else if (activeTab === 'user_scans' && selectedUserId) loadUserScans(selectedUserId, scanPage, scanChannelFilter, scanRiskFilter, scanSearch);
            }}
            className="px-3 py-1 bg-white border border-rose-200 rounded-lg text-rose-700 font-bold hover:bg-rose-100 transition-colors ml-4 shrink-0"
          >
            Retry
          </button>
        </div>
      )}

      {/* ─── TAB 1: OVERVIEW & METRICS ─── */}
      {activeTab === 'overview' && (
        <div className="space-y-6">
          {/* 6 Summary Cards */}
          <div className="grid grid-cols-2 lg:grid-cols-6 gap-3.5">
            {/* Total Users */}
            <div 
              onClick={() => setActiveTab('users')}
              className="bg-white border border-slate-200 hover:border-blue-300 rounded-2xl p-4 shadow-sm hover:shadow-md transition-all cursor-pointer space-y-1 group"
            >
              <div className="flex items-center justify-between text-slate-500">
                <span className="text-[11px] font-semibold group-hover:text-blue-600 transition-colors">Total Users</span>
                <Users className="w-4 h-4 text-blue-600" />
              </div>
              <p className="text-2xl font-black text-slate-900 font-mono">
                {overview?.total_users ?? (loading ? '...' : 0)}
              </p>
              <p className="text-[10px] text-blue-600 font-medium">Click to view directory →</p>
            </div>

            {/* Total Scans */}
            <div className="bg-white border border-slate-200 rounded-2xl p-4 shadow-sm space-y-1">
              <div className="flex items-center justify-between text-slate-500">
                <span className="text-[11px] font-semibold">Total Scans</span>
                <ScanLine className="w-4 h-4 text-indigo-600" />
              </div>
              <p className="text-2xl font-black text-slate-900 font-mono">
                {overview?.total_scans ?? (loading ? '...' : 0)}
              </p>
              <p className="text-[10px] text-slate-400 font-medium">Platform-wide scans</p>
            </div>

            {/* Email Scans */}
            <div className="bg-white border border-slate-200 rounded-2xl p-4 shadow-sm space-y-1">
              <div className="flex items-center justify-between text-slate-500">
                <span className="text-[11px] font-semibold">Email Scans</span>
                <Mail className="w-4 h-4 text-blue-500" />
              </div>
              <p className="text-2xl font-black text-slate-900 font-mono">
                {overview?.email_scans ?? (loading ? '...' : 0)}
              </p>
              <p className="text-[10px] text-slate-400 font-medium">Phishing analysis</p>
            </div>

            {/* WhatsApp / SMS Scans */}
            <div className="bg-white border border-slate-200 rounded-2xl p-4 shadow-sm space-y-1">
              <div className="flex items-center justify-between text-slate-500">
                <span className="text-[11px] font-semibold">Message Scans</span>
                <PhoneCall className="w-4 h-4 text-emerald-500" />
              </div>
              <p className="text-2xl font-black text-slate-900 font-mono">
                {overview?.message_scans ?? (loading ? '...' : 0)}
              </p>
              <p className="text-[10px] text-slate-400 font-medium">WhatsApp &amp; SMS</p>
            </div>

            {/* QR Code Scans */}
            <div className="bg-white border border-slate-200 rounded-2xl p-4 shadow-sm space-y-1">
              <div className="flex items-center justify-between text-slate-500">
                <span className="text-[11px] font-semibold">QR Scans</span>
                <QrCode className="w-4 h-4 text-amber-500" />
              </div>
              <p className="text-2xl font-black text-slate-900 font-mono">
                {overview?.qr_scans ?? (loading ? '...' : 0)}
              </p>
              <p className="text-[10px] text-slate-400 font-medium">Quishing forensics</p>
            </div>

            {/* High-Risk Scans */}
            <div className="bg-white border border-slate-200 rounded-2xl p-4 shadow-sm space-y-1 bg-gradient-to-br from-white to-rose-50/40">
              <div className="flex items-center justify-between text-slate-500">
                <span className="text-[11px] font-semibold text-rose-600">High-Risk</span>
                <ShieldAlert className="w-4 h-4 text-rose-600" />
              </div>
              <p className="text-2xl font-black text-rose-600 font-mono">
                {overview?.high_risk_scans ?? (loading ? '...' : 0)}
              </p>
              <p className="text-[10px] text-slate-400 font-medium">Critical &amp; High threats</p>
            </div>
          </div>

          {/* Recent Platform Activity */}
          <div className="bg-white border border-slate-200 rounded-3xl p-6 shadow-card space-y-4">
            <div className="flex items-center justify-between">
              <div>
                <h2 className="text-base font-bold text-slate-900 font-heading">Recent Platform Activity</h2>
                <p className="text-xs text-slate-500">Latest threat analysis executions across all users</p>
              </div>
              <button
                onClick={() => setActiveTab('users')}
                className="text-xs font-bold text-blue-600 hover:text-blue-700 inline-flex items-center space-x-1"
              >
                <span>Browse All Users ({usersResponse?.total ?? '...'})</span>
                <ChevronRight className="w-3.5 h-3.5" />
              </button>
            </div>

            {overview?.recent_activity && overview.recent_activity.length > 0 ? (
              <div className="overflow-x-auto">
                <table className="w-full text-left text-xs border-collapse">
                  <thead>
                    <tr className="border-b border-slate-100 text-slate-400 font-mono uppercase text-[10px]">
                      <th className="py-2.5 px-3">User</th>
                      <th className="py-2.5 px-3">Channel</th>
                      <th className="py-2.5 px-3">Category</th>
                      <th className="py-2.5 px-3">Payload Preview</th>
                      <th className="py-2.5 px-3">Risk Tier</th>
                      <th className="py-2.5 px-3">Date</th>
                      <th className="py-2.5 px-3 text-right">Action</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100">
                    {overview.recent_activity.map((scan) => (
                      <tr key={scan.id} className="hover:bg-slate-50/80 transition-colors">
                        <td className="py-3 px-3">
                          <div className="flex items-center space-x-2">
                            <div className="w-7 h-7 rounded-lg bg-gradient-to-br from-blue-600 to-indigo-600 text-white flex items-center justify-center font-bold text-xs font-mono shrink-0">
                              {scan.user_name?.charAt(0)?.toUpperCase() || 'U'}
                            </div>
                            <div>
                              <p className="font-bold text-slate-800">{scan.user_name}</p>
                              <p className="text-[10px] text-slate-400 font-mono">{scan.user_email}</p>
                            </div>
                          </div>
                        </td>
                        <td className="py-3 px-3">
                          <span className="inline-flex items-center space-x-1 px-2.5 py-0.5 rounded-full text-[10px] font-semibold bg-slate-100 text-slate-700 capitalize">
                            {getChannelIcon(scan.channel)}
                            <span>{scan.channel}</span>
                          </span>
                        </td>
                        <td className="py-3 px-3 font-semibold text-slate-700">
                          {scan.detected_category}
                        </td>
                        <td className="py-3 px-3 font-mono text-[11px] text-slate-500 max-w-xs truncate" title={scan.raw_input_preview}>
                          {scan.raw_input_preview || 'No content preview'}
                        </td>
                        <td className="py-3 px-3">
                          <span className={`inline-flex items-center px-2 py-0.5 rounded-full text-[10px] font-bold border ${getRiskBadge(scan.risk_tier)}`}>
                            {scan.risk_tier} ({scan.risk_score})
                          </span>
                        </td>
                        <td className="py-3 px-3 text-slate-400 font-mono text-[10px] whitespace-nowrap">
                          {formatDateTime(scan.created_at)}
                        </td>
                        <td className="py-3 px-3 text-right">
                          <button
                            onClick={() => handleSelectUser(scan.user_id)}
                            className="px-3 py-1 text-xs font-bold text-blue-600 bg-blue-50 hover:bg-blue-100 rounded-lg border border-blue-200 transition-colors"
                          >
                            Inspect User
                          </button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            ) : (
              <div className="py-12 text-center text-slate-400 text-xs">
                <ScanLine className="w-8 h-8 mx-auto mb-2 opacity-40" />
                <p>No recent scan activities found.</p>
              </div>
            )}
          </div>
        </div>
      )}

      {/* ─── TAB 2: USERS DIRECTORY ─── */}
      {activeTab === 'users' && (
        <div className="bg-white border border-slate-200 rounded-3xl p-6 sm:p-7 shadow-card space-y-5 animate-in fade-in">
          {/* Section Header & Search */}
          <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 pb-2 border-b border-slate-100">
            <div>
              <div className="flex items-center space-x-2">
                <h2 className="text-lg font-bold text-slate-900 font-heading">Registered User Directory</h2>
                <span className="px-2 py-0.5 rounded-full text-xs font-bold font-mono bg-blue-50 text-blue-700 border border-blue-200">
                  {filteredUsers.length} {filteredUsers.length === 1 ? 'User' : 'Users'}
                </span>
              </div>
              <p className="text-xs text-slate-500 mt-0.5">
                Manage registered platform accounts and click "View Scans" to inspect any user's individual threat history.
              </p>
            </div>

            <div className="flex flex-col sm:flex-row items-stretch sm:items-center gap-2.5">
              {/* Role filter */}
              <div className="flex items-center bg-slate-100 p-1 rounded-xl border border-slate-200 text-xs font-semibold">
                {(['all', 'admin', 'analyst'] as const).map((role) => (
                  <button
                    key={role}
                    onClick={() => {
                      setUserRoleFilter(role);
                      setUserPage(1);
                    }}
                    className={`px-2.5 py-1 rounded-lg capitalize transition-all ${
                      userRoleFilter === role
                        ? 'bg-white text-blue-600 shadow-sm font-bold'
                        : 'text-slate-600 hover:text-slate-900'
                    }`}
                  >
                    {role === 'all' ? 'All Roles' : role}
                  </button>
                ))}
              </div>

              {/* Search input */}
              <div className="relative w-full sm:w-64">
                <Search className="w-4 h-4 text-slate-400 absolute left-3 top-2.5" />
                <input
                  type="text"
                  value={userSearch}
                  onChange={(e) => {
                    setUserSearch(e.target.value);
                    setUserPage(1);
                  }}
                  placeholder="Search name, email, or ID..."
                  className="w-full pl-9 pr-3 py-1.5 bg-slate-50 border border-slate-200 rounded-xl text-xs focus:outline-none focus:ring-2 focus:ring-blue-500/20 focus:border-blue-500 transition-all"
                />
              </div>
            </div>
          </div>

          {/* User Table or Loading */}
          {loadingUsers ? (
            <div className="py-16 text-center space-y-3">
              <Loader2 className="w-7 h-7 text-blue-600 animate-spin mx-auto" />
              <p className="text-xs text-slate-500 font-semibold">Loading registered users...</p>
            </div>
          ) : filteredUsers.length > 0 ? (
            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs border-collapse">
                <thead>
                  <tr className="border-b border-slate-200 text-slate-400 font-mono uppercase text-[10px]">
                    <th className="py-3 px-3">User Profile</th>
                    <th className="py-3 px-3">Role</th>
                    <th className="py-3 px-3">Status</th>
                    <th className="py-3 px-3">Joined Date</th>
                    <th className="py-3 px-3">Scans Performed</th>
                    <th className="py-3 px-3">Last Active Scan</th>
                    <th className="py-3 px-3 text-right">Actions</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {filteredUsers.map((u) => (
                    <tr key={u.id} className="hover:bg-slate-50/80 transition-colors">
                      <td className="py-3.5 px-3">
                        <div className="flex items-center space-x-3">
                          <div className="w-8 h-8 rounded-xl bg-gradient-to-br from-blue-600 to-indigo-600 text-white flex items-center justify-center font-bold text-xs font-mono shrink-0 shadow-xs">
                            {u.display_name?.charAt(0)?.toUpperCase() || 'U'}
                          </div>
                          <div>
                            <p className="font-bold text-slate-900 text-sm">{u.display_name}</p>
                            <p className="text-[11px] text-slate-500 font-mono">{u.email}</p>
                          </div>
                        </div>
                      </td>

                      <td className="py-3.5 px-3">
                        <span
                          className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-[10px] font-bold border uppercase tracking-wider font-mono ${
                            u.user_role === 'admin'
                              ? 'bg-purple-50 text-purple-700 border-purple-200'
                              : 'bg-slate-100 text-slate-700 border-slate-200'
                          }`}
                        >
                          {u.user_role === 'admin' && <ShieldCheck className="w-3 h-3 mr-1 text-purple-600 inline" />}
                          {u.user_role || 'analyst'}
                        </span>
                      </td>

                      <td className="py-3.5 px-3">
                        {u.is_verified ? (
                          <span className="inline-flex items-center space-x-1 text-emerald-700 text-[11px] font-semibold bg-emerald-50 px-2 py-0.5 rounded-md border border-emerald-200">
                            <CheckCircle2 className="w-3.5 h-3.5 text-emerald-600" />
                            <span>Verified</span>
                          </span>
                        ) : (
                          <span className="inline-flex items-center space-x-1 text-amber-700 text-[11px] font-semibold bg-amber-50 px-2 py-0.5 rounded-md border border-amber-200">
                            <AlertTriangle className="w-3.5 h-3.5 text-amber-500" />
                            <span>Unverified</span>
                          </span>
                        )}
                      </td>

                      <td className="py-3.5 px-3 text-slate-600 font-mono text-[11px]">
                        {formatDate(u.created_at)}
                      </td>

                      <td className="py-3.5 px-3">
                        <span className="inline-flex items-center px-2.5 py-1 rounded-lg text-xs font-bold font-mono bg-blue-50 text-blue-700 border border-blue-200">
                          {u.total_scans} {u.total_scans === 1 ? 'scan' : 'scans'}
                        </span>
                      </td>

                      <td className="py-3.5 px-3 text-slate-500 font-mono text-[11px]">
                        {u.last_scan_date ? formatDateTime(u.last_scan_date) : 'No scans yet'}
                      </td>

                      <td className="py-3.5 px-3 text-right">
                        <button
                          onClick={() => handleSelectUser(u.id)}
                          className="px-3.5 py-1.5 text-xs font-bold text-white bg-blue-600 hover:bg-blue-700 rounded-xl shadow-sm shadow-blue-500/20 transition-all inline-flex items-center space-x-1 active:scale-95 cursor-pointer"
                        >
                          <span>View Scans ({u.total_scans})</span>
                          <ChevronRight className="w-3.5 h-3.5" />
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          ) : (
            <div className="py-14 text-center text-slate-400 text-xs space-y-2">
              <Users className="w-10 h-10 mx-auto opacity-30 text-slate-500" />
              <p className="font-bold text-slate-700 text-sm">No {userRoleFilter !== 'all' ? `${userRoleFilter} ` : ''}accounts found</p>
              <p className="text-slate-400">Try switching to 'All Roles' or clearing the search query.</p>
            </div>
          )}

          {/* User Directory Pagination */}
          {usersResponse && usersResponse.total_pages > 1 && (
            <div className="flex items-center justify-between pt-3 border-t border-slate-100 text-xs text-slate-500">
              <span>
                Page <strong className="text-slate-800">{usersResponse.page}</strong> of{' '}
                <strong className="text-slate-800">{usersResponse.total_pages}</strong> ({usersResponse.total} total accounts)
              </span>
              <div className="flex items-center space-x-1">
                <button
                  disabled={usersResponse.page <= 1}
                  onClick={() => setUserPage((p) => Math.max(1, p - 1))}
                  className="p-1.5 rounded-lg border border-slate-200 hover:bg-slate-50 disabled:opacity-40 disabled:cursor-not-allowed"
                >
                  <ChevronLeft className="w-4 h-4" />
                </button>
                <button
                  disabled={usersResponse.page >= usersResponse.total_pages}
                  onClick={() => setUserPage((p) => p + 1)}
                  className="p-1.5 rounded-lg border border-slate-200 hover:bg-slate-50 disabled:opacity-40 disabled:cursor-not-allowed"
                >
                  <ChevronRight className="w-4 h-4" />
                </button>
              </div>
            </div>
          )}
        </div>
      )}

      {/* ─── TAB 3: USER-WISE SCAN FORENSICS ─── */}
      {activeTab === 'user_scans' && (
        <div className="space-y-6 animate-in fade-in">
          {/* Selected User Header Card */}
          <div className="bg-white border border-slate-200 rounded-3xl p-6 shadow-card flex flex-col sm:flex-row sm:items-center justify-between gap-4">
            <div className="flex items-center space-x-4">
              <button
                onClick={() => setActiveTab('users')}
                className="p-2 text-slate-600 hover:text-slate-900 hover:bg-slate-100 rounded-xl border border-slate-200 transition-colors shrink-0"
                title="Back to User List"
              >
                <ArrowLeft className="w-4 h-4" />
              </button>
              <div className="w-12 h-12 rounded-2xl bg-gradient-to-tr from-blue-600 to-indigo-600 text-white flex items-center justify-center font-bold text-base font-mono shrink-0 shadow-sm">
                {selectedUserObj?.display_name?.charAt(0)?.toUpperCase() || 'U'}
              </div>
              <div>
                <div className="flex items-center space-x-2">
                  <h2 className="text-lg font-bold text-slate-900 font-heading">
                    {selectedUserObj?.display_name || 'Loading user...'}
                  </h2>
                  <span
                    className={`inline-flex items-center px-2 py-0.2 rounded-full text-[10px] font-bold border uppercase tracking-wider font-mono ${
                      selectedUserObj?.user_role === 'admin'
                        ? 'bg-purple-50 text-purple-700 border-purple-200'
                        : 'bg-slate-100 text-slate-700 border-slate-200'
                    }`}
                  >
                    {selectedUserObj?.user_role || 'analyst'}
                  </span>
                </div>
                <p className="text-xs text-slate-500 font-mono mt-0.5">
                  {selectedUserObj?.email} • ID: {selectedUserObj?.id || selectedUserId}
                </p>
              </div>
            </div>

            <div className="flex items-center space-x-4 text-xs text-slate-600 bg-slate-50 p-3 rounded-2xl border border-slate-200 self-start sm:self-auto font-mono">
              <div>
                <span className="text-[10px] text-slate-400 block font-bold">TOTAL SCANS</span>
                <span className="text-lg font-black text-blue-600">
                  {userScansResponse?.total ?? (loadingScans ? '...' : 0)}
                </span>
              </div>
              <div className="h-7 w-px bg-slate-200" />
              <div>
                <span className="text-[10px] text-slate-400 block font-bold">JOINED</span>
                <span className="text-xs font-semibold text-slate-700">
                  {formatDate(selectedUserObj?.created_at)}
                </span>
              </div>
            </div>
          </div>

          {/* User Scan Filter Controls */}
          <div className="bg-white border border-slate-200 rounded-2xl p-4 shadow-sm flex flex-col sm:flex-row sm:items-center justify-between gap-3">
            <div className="flex flex-wrap items-center gap-2 text-xs">
              {/* Channel filter */}
              <div className="flex items-center space-x-1 bg-slate-100 p-1 rounded-xl border border-slate-200 font-semibold">
                <span className="text-[10px] text-slate-400 px-1 font-mono uppercase">Channel:</span>
                {(['all', 'email', 'sms', 'whatsapp', 'qr'] as const).map((ch) => (
                  <button
                    key={ch}
                    onClick={() => {
                      setScanChannelFilter(ch);
                      setScanPage(1);
                    }}
                    className={`px-2.5 py-1 rounded-lg capitalize transition-all ${
                      scanChannelFilter === ch
                        ? 'bg-white text-blue-600 shadow-sm font-bold'
                        : 'text-slate-600 hover:text-slate-900'
                    }`}
                  >
                    {ch}
                  </button>
                ))}
              </div>

              {/* Risk Tier filter */}
              <div className="flex items-center space-x-1 bg-slate-100 p-1 rounded-xl border border-slate-200 font-semibold">
                <span className="text-[10px] text-slate-400 px-1 font-mono uppercase">Risk:</span>
                {(['all', 'Critical', 'High', 'Medium', 'Low'] as const).map((tier) => (
                  <button
                    key={tier}
                    onClick={() => {
                      setScanRiskFilter(tier);
                      setScanPage(1);
                    }}
                    className={`px-2 py-1 rounded-lg transition-all ${
                      scanRiskFilter === tier
                        ? 'bg-white text-blue-600 shadow-sm font-bold'
                        : 'text-slate-600 hover:text-slate-900'
                    }`}
                  >
                    {tier}
                  </button>
                ))}
              </div>
            </div>

            {/* Keyword Search */}
            <div className="relative w-full sm:w-60">
              <Search className="w-3.5 h-3.5 text-slate-400 absolute left-3 top-2.5" />
              <input
                type="text"
                value={scanSearch}
                onChange={(e) => {
                  setScanSearch(e.target.value);
                  setScanPage(1);
                }}
                placeholder="Search payload content..."
                className="w-full pl-8 pr-3 py-1.5 bg-slate-50 border border-slate-200 rounded-xl text-xs focus:outline-none focus:ring-2 focus:ring-blue-500/20 focus:border-blue-500"
              />
            </div>
          </div>

          {/* User Scans List */}
          {loadingScans ? (
            <div className="bg-white border border-slate-200 rounded-3xl p-16 text-center shadow-card space-y-3">
              <Loader2 className="w-7 h-7 animate-spin text-blue-600 mx-auto" />
              <p className="text-xs text-slate-500 font-semibold">Retrieving scan records for this user...</p>
            </div>
          ) : userScansResponse?.scans && userScansResponse.scans.length > 0 ? (
            <div className="space-y-4">
              {userScansResponse.scans.map((scan) => (
                <div
                  key={scan.id}
                  className="bg-white border border-slate-200 rounded-2xl p-5 shadow-card hover:border-blue-200 transition-all space-y-3"
                >
                  {/* Scan Header */}
                  <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 border-b border-slate-100 pb-3">
                    <div className="flex items-center space-x-2.5">
                      <span className="inline-flex items-center space-x-1.5 px-2.5 py-1 rounded-lg text-xs font-bold bg-slate-100 text-slate-700 capitalize border border-slate-200">
                        {getChannelIcon(scan.channel)}
                        <span>{scan.channel}</span>
                      </span>
                      <span className="text-xs font-bold text-slate-800">{scan.detected_category}</span>
                      <span className="text-[10px] font-mono text-slate-400">ID: {scan.id}</span>
                    </div>

                    <div className="flex items-center space-x-2">
                      <span
                        className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-bold border ${getRiskBadge(
                          scan.risk_tier
                        )}`}
                      >
                        {scan.risk_tier} ({scan.risk_score}/100)
                      </span>
                      <span className="text-[10px] text-slate-400 font-mono">
                        {formatDateTime(scan.created_at)}
                      </span>
                    </div>
                  </div>

                  {/* Decoded QR URL (if present) */}
                  {scan.decoded_qr_url && (
                    <div className="bg-amber-50/70 border border-amber-200 rounded-xl p-2.5 text-xs text-amber-900 font-mono break-all flex items-center space-x-2">
                      <QrCode className="w-4 h-4 text-amber-700 shrink-0" />
                      <div>
                        <span className="font-bold text-amber-800 mr-1">Decoded QR Destination:</span>
                        <span>{scan.decoded_qr_url}</span>
                      </div>
                    </div>
                  )}

                  {/* Payload Preview */}
                  <div className="bg-slate-50 border border-slate-200 rounded-xl p-3">
                    <span className="text-[10px] font-mono uppercase text-slate-400 font-bold block mb-1">
                      Payload Preview
                    </span>
                    <p className="text-xs text-slate-700 font-mono whitespace-pre-wrap break-words leading-relaxed max-h-32 overflow-y-auto">
                      {scan.raw_input_preview || '(No raw input captured)'}
                    </p>
                  </div>

                  {/* Forensic Indicators */}
                  {scan.indicators && scan.indicators.length > 0 && (
                    <div>
                      <span className="text-[10px] font-mono uppercase text-slate-400 font-bold block mb-1.5">
                        Detected Forensic Indicators
                      </span>
                      <div className="flex flex-wrap gap-1.5">
                        {scan.indicators.map((ind, i) => (
                          <span
                            key={i}
                            className="inline-flex items-center space-x-1 px-2.5 py-0.5 rounded-lg text-[10px] font-medium bg-rose-50 text-rose-700 border border-rose-200 font-mono"
                          >
                            <AlertCircle className="w-3 h-3 text-rose-500 shrink-0" />
                            <span>{ind}</span>
                          </span>
                        ))}
                      </div>
                    </div>
                  )}

                  {/* Short Summary / Verdict */}
                  {scan.short_summary && (
                    <div className="text-xs text-slate-600 bg-blue-50/50 border border-blue-100 rounded-xl p-3">
                      <span className="font-bold text-blue-900 mr-1.5">Analysis Verdict:</span>
                      <span>{scan.short_summary}</span>
                    </div>
                  )}
                </div>
              ))}

              {/* Scans Pagination */}
              {userScansResponse.total_pages > 1 && (
                <div className="flex items-center justify-between pt-3 text-xs text-slate-500 bg-white border border-slate-200 rounded-2xl p-4">
                  <span>
                    Page <strong className="text-slate-800">{userScansResponse.page}</strong> of{' '}
                    <strong className="text-slate-800">{userScansResponse.total_pages}</strong> (
                    {userScansResponse.total} scans)
                  </span>
                  <div className="flex items-center space-x-1">
                    <button
                      disabled={userScansResponse.page <= 1}
                      onClick={() => setScanPage((p) => Math.max(1, p - 1))}
                      className="p-1.5 rounded-lg border border-slate-200 hover:bg-slate-50 disabled:opacity-40 disabled:cursor-not-allowed"
                    >
                      <ChevronLeft className="w-4 h-4" />
                    </button>
                    <button
                      disabled={userScansResponse.page >= userScansResponse.total_pages}
                      onClick={() => setScanPage((p) => p + 1)}
                      className="p-1.5 rounded-lg border border-slate-200 hover:bg-slate-50 disabled:opacity-40 disabled:cursor-not-allowed"
                    >
                      <ChevronRight className="w-4 h-4" />
                    </button>
                  </div>
                </div>
              )}
            </div>
          ) : (
            <div className="bg-white border border-slate-200 rounded-3xl p-14 text-center shadow-card space-y-2 text-slate-400 text-xs">
              <ScanLine className="w-10 h-10 mx-auto opacity-30 text-slate-500" />
              <p className="font-bold text-slate-700 text-sm">No scan records found for this user</p>
              <p>This user has not submitted any payloads matching the selected filters.</p>
            </div>
          )}
        </div>
      )}
    </div>
  );
};
