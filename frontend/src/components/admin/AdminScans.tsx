import React, { useState } from 'react';
import { motion } from 'framer-motion';
import { ScanLine } from 'lucide-react';
import type { AdminRecentScan } from '../../types/scan';
import { api } from '../../services/api';
import { formatDateTime } from '../../lib/ui';
import { fadeUp } from '../../lib/motion';
import { useApi, useDebounced } from '../../lib/hooks';
import { DataTable, type Column } from '../ui/DataTable';
import { ChannelBadge, RiskBadge } from '../ui/Badges';
import { Pagination } from '../ui/Pagination';
import { Alert, EmptyState, LoadingState } from '../ui/States';
import { Button } from '../ui/Button';
import { ScanFilters, type ScanFilterState } from './ScanFilters';
import { UserAvatar } from './UserAvatar';

const PAGE_SIZE = 15;

/** Every scan on the platform, via GET /admin/scans. */
export const AdminScans: React.FC<{ refreshKey: number; onInvestigate: (userId: string) => void }> = ({ refreshKey, onInvestigate }) => {
  const [filters, setFilters] = useState<ScanFilterState>({ channel: 'all', risk: 'all', search: '' });
  const [page, setPage] = useState(1);
  const search = useDebounced(filters.search.trim());

  const { data, loading, error, reload } = useApi(
    () => api.getAdminAllScans({
      page,
      page_size: PAGE_SIZE,
      channel: filters.channel !== 'all' ? filters.channel : undefined,
      risk_tier: filters.risk !== 'all' ? filters.risk : undefined,
      search: search || undefined,
    }),
    [page, filters.channel, filters.risk, search, refreshKey],
    'Failed to load scans.',
  );

  const columns: Column<AdminRecentScan>[] = [
    { key: 'user', header: 'User', hideOnMobile: true, render: (s) => (
      <div className="flex items-center gap-2.5">
        <UserAvatar name={s.user_name} />
        <div className="min-w-0"><p className="truncate font-medium text-slate-100">{s.user_name}</p><p className="truncate font-mono text-[11px] text-slate-500">{s.user_email}</p></div>
      </div>
    ) },
    { key: 'channel', header: 'Channel', render: (s) => <ChannelBadge channel={s.channel} /> },
    { key: 'category', header: 'Category', render: (s) => <span className="text-slate-200">{s.detected_category}</span> },
    { key: 'preview', header: 'Payload', hideOnMobile: true, className: 'max-w-60', render: (s) => <span className="block truncate font-mono text-xs text-slate-500" title={s.raw_input_preview}>{s.raw_input_preview || '—'}</span> },
    { key: 'risk', header: 'Risk', render: (s) => <RiskBadge tier={s.risk_tier} score={s.risk_score} /> },
    { key: 'date', header: 'When', render: (s) => <span className="whitespace-nowrap font-mono text-xs text-slate-400">{formatDateTime(s.created_at)}</span> },
  ];

  return (
    <motion.section variants={fadeUp} initial="hidden" animate="show" className="panel overflow-hidden">
      <div className="space-y-4 border-b border-line p-4 sm:p-5">
        <div>
          <h2 className="text-[15px] font-semibold">All platform scans</h2>
          <p className="text-[13px] text-slate-400">{data ? `${data.total.toLocaleString()} matching scan${data.total === 1 ? '' : 's'} — select one to investigate its user` : 'Every analysis across all users'}</p>
        </div>
        <ScanFilters value={filters} onChange={(f) => { setFilters(f); setPage(1); }} />
      </div>
      <div className="p-2 sm:p-3">
        {error && <Alert className="m-2" action={<Button size="sm" variant="secondary" onClick={reload}>Retry</Button>}>{error}</Alert>}
        {loading && !data ? <LoadingState label="Loading scans…" /> : (
          <DataTable
            rows={data?.scans ?? []}
            columns={columns}
            rowKey={(s) => s.id}
            onRowClick={(s) => onInvestigate(s.user_id)}
            mobileTitle={(s) => (
              <div className="flex items-center gap-2.5"><UserAvatar name={s.user_name} /><div className="min-w-0"><p className="truncate font-medium text-slate-100">{s.user_name}</p><p className="truncate font-mono text-[11px] text-slate-500">{s.user_email}</p></div></div>
            )}
            empty={<EmptyState icon={ScanLine} title="No scans match these filters" />}
          />
        )}
      </div>
      {data && data.total_pages > 1 && (
        <div className="border-t border-line p-4">
          <Pagination page={data.page} totalPages={data.total_pages} onChange={setPage} summary={<>Page {data.page} of {data.total_pages}</>} />
        </div>
      )}
    </motion.section>
  );
};
