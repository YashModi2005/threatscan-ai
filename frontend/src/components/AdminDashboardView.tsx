import React, { useState } from 'react';
import { AnimatePresence, motion } from 'framer-motion';
import { Layers, RefreshCw, ScanLine, ShieldHalf, UserSearch, Users } from 'lucide-react';
import { api } from '../services/api';
import { useApi } from '../lib/hooks';
import { stagger } from '../lib/motion';
import { PageHeader } from './ui/PageHeader';
import { SegmentedTabs } from './ui/SegmentedTabs';
import { Alert } from './ui/States';
import { Button } from './ui/Button';
import { AdminOverview } from './admin/AdminOverview';
import { AdminUsers } from './admin/AdminUsers';
import { AdminScans } from './admin/AdminScans';
import { AdminUserScans } from './admin/AdminUserScans';

type Tab = 'overview' | 'users' | 'scans' | 'user_scans';

export const AdminDashboardView: React.FC = () => {
  const [tab, setTab] = useState<Tab>('overview');
  const [selectedUserId, setSelectedUserId] = useState<string | null>(null);
  const [refreshKey, setRefreshKey] = useState(0);
  const overview = useApi(() => api.getAdminOverview(), [refreshKey], 'Unauthorized: Administrator access required.');

  const investigate = (userId: string) => {
    setSelectedUserId(userId);
    setTab('user_scans');
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  // Header details for the investigated user before their scans load, taken from recent activity
  const recent = overview.data?.recent_activity.find((a) => a.user_id === selectedUserId);
  const fallbackUser = recent ? { id: recent.user_id, display_name: recent.user_name, email: recent.user_email, user_role: 'analyst', created_at: recent.created_at } : null;

  const tabs = [
    { value: 'overview' as const, label: 'Overview', icon: Layers },
    { value: 'users' as const, label: 'Users', icon: Users, count: overview.data?.total_users },
    { value: 'scans' as const, label: 'All scans', icon: ScanLine, count: overview.data?.total_scans },
    ...(selectedUserId ? [{ value: 'user_scans' as const, label: 'Investigation', icon: UserSearch }] : []),
  ];

  return (
    <motion.div variants={stagger} initial="hidden" animate="show" className="space-y-6">
      <PageHeader
        eyebrow="Security operations center"
        icon={ShieldHalf}
        title={<span className="flex flex-wrap items-center gap-3">Admin console <span className="rounded-md border border-violet-400/30 bg-violet-400/10 px-2 py-0.5 font-mono text-[11px] font-medium uppercase tracking-wider text-violet-200">Administrator</span></span>}
        description="Platform-wide threat monitoring, the registered user directory, and per-user scan investigations."
        actions={
          <Button
            variant="secondary"
            size="sm"
            icon={RefreshCw}
            loading={overview.loading && !!overview.data}
            onClick={() => setRefreshKey((k) => k + 1)}
          >
            Refresh
          </Button>
        }
      />

      <div className="sticky top-16 z-10 -mx-4 bg-ink-950/95 px-4 py-2 sm:-mx-6 sm:px-6 lg:-mx-8 lg:px-8">
        <SegmentedTabs value={tab} onChange={setTab} options={tabs} ariaLabel="Admin sections" />
      </div>

      {overview.error && tab === 'overview' && (
        <Alert title="Notice" action={<Button size="sm" variant="secondary" onClick={overview.reload}>Retry</Button>}>{overview.error}</Alert>
      )}

      <AnimatePresence mode="wait">
        <motion.div key={tab === 'user_scans' ? `u-${selectedUserId}` : tab} initial={{ opacity: 0, y: 8 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0, y: -6 }} transition={{ duration: 0.22 }}>
          {tab === 'overview' && <AdminOverview overview={overview.data} loading={overview.loading} onOpenUsers={() => setTab('users')} onInvestigate={investigate} />}
          {tab === 'users' && <AdminUsers refreshKey={refreshKey} onSelectUser={investigate} />}
          {tab === 'scans' && <AdminScans refreshKey={refreshKey} onInvestigate={investigate} />}
          {tab === 'user_scans' && selectedUserId && (
            <AdminUserScans userId={selectedUserId} fallbackUser={fallbackUser} refreshKey={refreshKey} onBack={() => setTab('users')} />
          )}
        </motion.div>
      </AnimatePresence>
    </motion.div>
  );
};
