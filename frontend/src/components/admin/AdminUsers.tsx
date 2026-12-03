import React, { useState } from 'react';
import { motion } from 'framer-motion';
import { AlertTriangle, CheckCircle2, ChevronRight, Search, ShieldCheck, Users } from 'lucide-react';
import type { AdminUserItem } from '../../types/scan';
import { api } from '../../services/api';
import { cn, formatDate, formatDateTime } from '../../lib/ui';
import { fadeUp } from '../../lib/motion';
import { useApi, useDebounced } from '../../lib/hooks';
import { DataTable, type Column } from '../ui/DataTable';
import { SegmentedTabs } from '../ui/SegmentedTabs';
import { Pagination } from '../ui/Pagination';
import { Alert, EmptyState, LoadingState } from '../ui/States';
import { Button } from '../ui/Button';
import { UserAvatar } from './UserAvatar';

const PAGE_SIZE = 10;
type Role = 'all' | 'admin' | 'analyst';

export const RoleBadge: React.FC<{ role?: string }> = ({ role }) => (
  <span className={cn('inline-flex items-center gap-1 rounded-md border px-2 py-0.5 font-mono text-[10.5px] uppercase', role === 'admin' ? 'border-violet-400/30 bg-violet-400/10 text-violet-200' : 'border-line bg-white/[0.04] text-slate-400')}>
    {role === 'admin' && <ShieldCheck className="size-3" />}
    {role || 'analyst'}
  </span>
);

export const AdminUsers: React.FC<{ refreshKey: number; onSelectUser: (id: string) => void }> = ({ refreshKey, onSelectUser }) => {
  const [search, setSearch] = useState('');
  const [role, setRole] = useState<Role>('all');
  const [page, setPage] = useState(1);
  const debounced = useDebounced(search.trim());

  const { data, loading, error, reload } = useApi(
    () => api.getAdminUsers({ page, page_size: PAGE_SIZE, search: debounced || undefined, role: role !== 'all' ? role : undefined }),
    [page, debounced, role, refreshKey],
    'Failed to fetch user directory.',
  );

  // Client-side pass keeps results responsive while the debounced request is in flight
  const q = search.toLowerCase().trim();
  const users = (data?.users ?? []).filter((u) =>
    (role === 'all' || (u.user_role || 'analyst').toLowerCase() === role) &&
    (!q || [u.display_name, u.email, u.id].some((v) => (v || '').toLowerCase().includes(q))),
  );

  const columns: Column<AdminUserItem>[] = [
    { key: 'user', header: 'User', hideOnMobile: true, render: (u) => (
      <div className="flex items-center gap-3">
        <UserAvatar name={u.display_name} />
        <div className="min-w-0">
          <p className="truncate font-medium text-slate-100">{u.display_name}</p>
          <p className="truncate font-mono text-[11px] text-slate-500">{u.email}</p>
        </div>
      </div>
    ) },
    { key: 'role', header: 'Role', render: (u) => <RoleBadge role={u.user_role} /> },
    { key: 'status', header: 'Status', render: (u) => u.is_verified
      ? <span className="inline-flex items-center gap-1 text-xs text-emerald-300"><CheckCircle2 className="size-3.5" />Verified</span>
      : <span className="inline-flex items-center gap-1 text-xs text-amber-300"><AlertTriangle className="size-3.5" />Unverified</span> },
    { key: 'joined', header: 'Joined', render: (u) => <span className="font-mono text-xs text-slate-400">{formatDate(u.created_at)}</span> },
    { key: 'scans', header: 'Scans', render: (u) => <span className="font-mono text-[13px] text-slate-100">{u.total_scans}</span> },
    { key: 'last', header: 'Last scan', render: (u) => <span className="font-mono text-xs text-slate-400">{u.last_scan_date ? formatDateTime(u.last_scan_date) : 'No scans yet'}</span> },
    { key: 'act', header: '', align: 'right', render: (u) => (
      <Button variant="outline" size="sm" iconRight={ChevronRight} onClick={(e) => { e.stopPropagation(); onSelectUser(u.id); }}>View scans</Button>
    ) },
  ];

  return (
    <motion.section variants={fadeUp} initial="hidden" animate="show" className="panel overflow-hidden">
      <div className="flex flex-col gap-3 border-b border-line p-4 sm:p-5 md:flex-row md:items-center md:justify-between">
        <div>
          <h2 className="text-[15px] font-semibold">User directory</h2>
          <p className="text-[13px] text-slate-400">{data ? `${data.total} registered account${data.total === 1 ? '' : 's'}` : 'Registered platform accounts'}</p>
        </div>
        <div className="flex flex-col gap-2 sm:flex-row sm:items-center">
          <SegmentedTabs size="sm" value={role} onChange={(r) => { setRole(r); setPage(1); }} ariaLabel="Filter by role" options={[{ value: 'all', label: 'All roles' }, { value: 'admin', label: 'Admin' }, { value: 'analyst', label: 'Analyst' }]} />
          <div className="relative sm:w-64">
            <Search className="pointer-events-none absolute left-3 top-1/2 size-4 -translate-y-1/2 text-slate-500" />
            <input value={search} onChange={(e) => { setSearch(e.target.value); setPage(1); }} placeholder="Name, email or ID…" aria-label="Search users" className="field h-9 pl-9 pr-3 text-[13px]" />
          </div>
        </div>
      </div>

      <div className="p-2 sm:p-3">
        {error && <Alert className="m-2" action={<Button size="sm" variant="secondary" onClick={reload}>Retry</Button>}>{error}</Alert>}
        {loading && !data ? <LoadingState label="Loading users…" /> : (
          <DataTable
            rows={users}
            columns={columns}
            rowKey={(u) => u.id}
            onRowClick={(u) => onSelectUser(u.id)}
            mobileTitle={(u) => (
              <div className="flex items-center gap-3"><UserAvatar name={u.display_name} /><div className="min-w-0"><p className="truncate font-medium text-slate-100">{u.display_name}</p><p className="truncate font-mono text-[11px] text-slate-500">{u.email}</p></div></div>
            )}
            empty={<EmptyState icon={Users} title={`No ${role !== 'all' ? `${role} ` : ''}accounts found`} description="Try another role or clear the search." />}
          />
        )}
      </div>

      {data && data.total_pages > 1 && (
        <div className="border-t border-line p-4">
          <Pagination page={data.page} totalPages={data.total_pages} onChange={setPage} summary={<>{data.total} accounts</>} />
        </div>
      )}
    </motion.section>
  );
};
