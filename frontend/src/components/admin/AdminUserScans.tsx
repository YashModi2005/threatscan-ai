import React, { useState } from 'react';
import { motion } from 'framer-motion';
import { AlertCircle, ArrowLeft, QrCode, ScanLine } from 'lucide-react';
import type { AdminUserItem } from '../../types/scan';
import { api } from '../../services/api';
import { formatDate, formatDateTime, tierStyle } from '../../lib/ui';
import { fadeUp, stagger } from '../../lib/motion';
import { useApi, useDebounced } from '../../lib/hooks';
import { ChannelBadge, RiskBadge } from '../ui/Badges';
import { Pagination } from '../ui/Pagination';
import { Alert, EmptyState, LoadingState } from '../ui/States';
import { Button } from '../ui/Button';
import { ScanFilters, type ScanFilterState } from './ScanFilters';
import { RoleBadge } from './AdminUsers';
import { UserAvatar } from './UserAvatar';

const PAGE_SIZE = 10;

interface AdminUserScansProps {
  userId: string;
  /** Known details for the header while the request is in flight. */
  fallbackUser?: Pick<AdminUserItem, 'id' | 'display_name' | 'email' | 'user_role' | 'created_at'> | null;
  refreshKey: number;
  onBack: () => void;
}

export const AdminUserScans: React.FC<AdminUserScansProps> = ({ userId, fallbackUser, refreshKey, onBack }) => {
  const [filters, setFilters] = useState<ScanFilterState>({ channel: 'all', risk: 'all', search: '' });
  const [page, setPage] = useState(1);
  const search = useDebounced(filters.search.trim());

  const { data, loading, error, reload } = useApi(
    () => api.getAdminUserScans(userId, {
      page,
      page_size: PAGE_SIZE,
      channel: filters.channel !== 'all' ? filters.channel : undefined,
      risk_tier: filters.risk !== 'all' ? filters.risk : undefined,
      search: search || undefined,
    }),
    [userId, page, filters.channel, filters.risk, search, refreshKey],
    'Failed to fetch user scan records.',
  );

  const user = data?.user ?? fallbackUser;

  return (
    <motion.div variants={stagger} initial="hidden" animate="show" className="space-y-6">
      <motion.section variants={fadeUp} className="panel flex flex-col gap-5 p-5 sm:flex-row sm:items-center sm:justify-between sm:p-6">
        <div className="flex items-center gap-4">
          <Button variant="secondary" size="sm" icon={ArrowLeft} onClick={onBack} aria-label="Back to user directory" className="px-2.5" />
          <UserAvatar name={user?.display_name} className="size-12 rounded-xl text-base" />
          <div className="min-w-0">
            <div className="flex flex-wrap items-center gap-2">
              <h2 className="text-lg font-semibold">{user?.display_name ?? 'Loading user…'}</h2>
              <RoleBadge role={user?.user_role} />
            </div>
            <p className="truncate font-mono text-xs text-slate-500">{user?.email} · {user?.id ?? userId}</p>
          </div>
        </div>
        <dl className="flex gap-6 rounded-xl border border-line bg-ink-950/40 px-5 py-3">
          <div><dt className="font-mono text-[10px] uppercase tracking-wider text-slate-500">Total scans</dt><dd className="text-xl font-semibold text-sky-200">{data?.total ?? '—'}</dd></div>
          <div className="w-px bg-line" />
          <div><dt className="font-mono text-[10px] uppercase tracking-wider text-slate-500">Joined</dt><dd className="mt-1 text-[13px] text-slate-200">{formatDate(user?.created_at)}</dd></div>
        </dl>
      </motion.section>

      <motion.div variants={fadeUp} className="panel p-4">
        <ScanFilters value={filters} onChange={(f) => { setFilters(f); setPage(1); }} />
      </motion.div>

      {error && <Alert action={<Button size="sm" variant="secondary" onClick={reload}>Retry</Button>}>{error}</Alert>}

      {loading && !data ? (
        <div className="panel"><LoadingState label="Retrieving scan records…" /></div>
      ) : data?.scans.length ? (
        <motion.ul key={`${page}-${filters.channel}-${filters.risk}-${search}`} variants={stagger} initial="hidden" animate="show" className="space-y-3">
          {data.scans.map((scan) => (
            <motion.li key={scan.id} variants={fadeUp} className="panel panel-interactive space-y-3 p-4 sm:p-5" style={{ borderLeft: `2px solid ${tierStyle(scan.risk_tier).color}` }}>
              <div className="flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
                <div className="flex flex-wrap items-center gap-2">
                  <ChannelBadge channel={scan.channel} />
                  <span className="font-medium text-slate-100">{scan.detected_category}</span>
                  <span className="font-mono text-[11px] text-slate-500">{scan.id}</span>
                </div>
                <div className="flex items-center gap-3">
                  <RiskBadge tier={scan.risk_tier} score={scan.risk_score} />
                  <span className="font-mono text-[11px] text-slate-500">{formatDateTime(scan.created_at)}</span>
                </div>
              </div>

              {scan.decoded_qr_url && (
                <p className="flex items-start gap-2 rounded-lg border border-violet-400/25 bg-violet-400/[0.06] p-2.5 font-mono text-xs text-violet-200">
                  <QrCode className="mt-0.5 size-3.5 shrink-0" /><span className="break-all">{scan.decoded_qr_url}</span>
                </p>
              )}

              <pre className="max-h-28 overflow-y-auto whitespace-pre-wrap break-words rounded-lg border border-line bg-ink-950/50 p-3 font-mono text-xs leading-relaxed text-slate-400">{scan.raw_input_preview || '(No raw input captured)'}</pre>

              {scan.indicators?.length > 0 && (
                <div className="flex flex-wrap gap-1.5">
                  {scan.indicators.map((ind, i) => (
                    <span key={i} className="inline-flex items-center gap-1 rounded-md border border-rose-500/25 bg-rose-500/[0.07] px-2 py-0.5 font-mono text-[11px] text-rose-200">
                      <AlertCircle className="size-3" />{ind}
                    </span>
                  ))}
                </div>
              )}

              {scan.short_summary && <p className="text-[13px] text-slate-300"><span className="text-slate-500">Verdict: </span>{scan.short_summary}</p>}
            </motion.li>
          ))}
        </motion.ul>
      ) : (
        <div className="panel"><EmptyState icon={ScanLine} title="No scan records found" description="This user has no scans matching the selected filters." /></div>
      )}

      {data && data.total_pages > 1 && (
        <div className="panel p-4">
          <Pagination page={data.page} totalPages={data.total_pages} onChange={setPage} summary={<>{data.total} scans</>} />
        </div>
      )}
    </motion.div>
  );
};
