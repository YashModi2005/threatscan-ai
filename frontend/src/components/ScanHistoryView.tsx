import React, { useEffect, useState } from 'react';
import { motion } from 'framer-motion';
import { Eye, FilterX, History, Plus, Search, Trash2 } from 'lucide-react';
import type { ChannelType, RiskTier, ScanPage, ScanSummaryItem } from '../types/scan';
import { api } from '../services/api';
import { CHANNELS, errorMessage, formatDateTime, RISK_TIERS, tierStyle } from '../lib/ui';
import { stagger } from '../lib/motion';
import { PageHeader } from './ui/PageHeader';
import { Button } from './ui/Button';
import { DataTable, type Column } from './ui/DataTable';
import { ChannelBadge, RiskBadge } from './ui/Badges';
import { SegmentedTabs } from './ui/SegmentedTabs';
import { Pagination } from './ui/Pagination';
import { Alert, EmptyState, LoadingState } from './ui/States';

interface ScanHistoryViewProps {
  /** Bumped after a scan is created or deleted so the current page refetches. */
  refreshKey: number;
  onSelectScan: (scanId: string) => void;
  onDeleteScan?: (scanId: string) => void;
  onNewScan: () => void;
}

const PAGE_SIZE = 10;

export const ScanHistoryView: React.FC<ScanHistoryViewProps> = ({ refreshKey, onSelectScan, onDeleteScan, onNewScan }) => {
  const [query, setQuery] = useState('');
  const [search, setSearch] = useState(''); // debounced copy of `query` that is sent to the server
  const [tierFilter, setTierFilter] = useState<'All' | RiskTier>('All');
  const [channelFilter, setChannelFilter] = useState<'All' | ChannelType>('All');
  const [page, setPage] = useState(1);
  const [data, setData] = useState<ScanPage | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [retry, setRetry] = useState(0);

  useEffect(() => {
    const t = setTimeout(() => { setSearch(query.trim()); setPage(1); }, 300);
    return () => clearTimeout(t);
  }, [query]);

  useEffect(() => {
    let cancelled = false;
    setLoading(true);
    setError(null);
    api.getScanPage({
      page,
      page_size: PAGE_SIZE,
      channel: channelFilter === 'All' ? undefined : channelFilter,
      risk_tier: tierFilter === 'All' ? undefined : tierFilter,
      search: search || undefined,
    })
      .then((res) => {
        if (cancelled) return;
        // A delete can empty the last page: step back to the new last page
        if (res.items.length === 0 && res.total > 0 && page > res.total_pages) setPage(res.total_pages);
        else setData(res);
      })
      .catch((err) => { if (!cancelled) setError(errorMessage(err, 'Failed to load scan history.')); })
      .finally(() => { if (!cancelled) setLoading(false); });
    return () => { cancelled = true; };
  }, [page, search, tierFilter, channelFilter, refreshKey, retry]);

  const pageRows = data?.items ?? [];
  const total = data?.total ?? 0;
  const current = data?.page ?? page;
  const totalPages = data?.total_pages ?? 1;
  const filtersActive = !!query || tierFilter !== 'All' || channelFilter !== 'All';
  const resetFilters = () => { setQuery(''); setSearch(''); setTierFilter('All'); setChannelFilter('All'); setPage(1); };
  const tierCounts: Partial<Record<RiskTier, number>> = data?.tier_counts ?? {};
  const allTiersCount = RISK_TIERS.reduce((a, t) => a + (tierCounts[t] ?? 0), 0);

  const columns: Column<ScanSummaryItem>[] = [
    { key: 'category', header: 'Threat', hideOnMobile: true, render: (s) => (
      <div className="min-w-0">
        <p className="max-w-72 truncate font-medium text-slate-100 transition-colors group-hover:text-sky-200">{s.detected_category}</p>
        <p className="font-mono text-[11px] text-slate-500">{s.id}</p>
      </div>
    ) },
    { key: 'channel', header: 'Channel', render: (s) => <ChannelBadge channel={s.channel} /> },
    { key: 'tier', header: 'Verdict', render: (s) => <RiskBadge tier={s.risk_tier} /> },
    { key: 'score', header: 'Score', render: (s) => (
      <div className="flex items-center gap-2">
        <span className="w-7 font-mono text-[13px] font-semibold tabular-nums" style={{ color: tierStyle(s.risk_tier).color }}>{Math.round(s.risk_score)}</span>
        <span className="hidden h-1 w-16 overflow-hidden rounded-full bg-white/5 lg:block">
          <span className="block h-full rounded-full" style={{ width: `${s.risk_score}%`, background: tierStyle(s.risk_tier).color }} />
        </span>
      </div>
    ) },
    { key: 'date', header: 'Scanned', render: (s) => <span className="whitespace-nowrap font-mono text-xs text-slate-400">{formatDateTime(s.created_at)}</span> },
    { key: 'actions', header: '', align: 'right', render: (s) => (
      <div className="flex justify-end gap-1" onClick={(e) => e.stopPropagation()}>
        <Button variant="ghost" size="sm" icon={Eye} onClick={() => onSelectScan(s.id)}>Report</Button>
        {onDeleteScan && (
          <button onClick={() => onDeleteScan(s.id)} aria-label={`Delete scan ${s.id}`} className="rounded-lg p-2 text-slate-500 transition hover:bg-rose-500/10 hover:text-rose-300">
            <Trash2 className="size-4" />
          </button>
        )}
      </div>
    ) },
  ];

  return (
    <motion.div variants={stagger} initial="hidden" animate="show" className="space-y-6">
      <PageHeader
        eyebrow="Forensic ledger"
        icon={History}
        title="Scan history"
        description="Every scan you've run, with its verdict and full report. Select a row to reopen the analysis."
        actions={<Button icon={Plus} onClick={onNewScan}>New scan</Button>}
      />

      <motion.section variants={stagger} className="panel overflow-hidden">
        {/* Filters */}
        <div className="space-y-3 border-b border-line p-4 sm:p-5">
          <div className="flex flex-col gap-3 lg:flex-row lg:items-center lg:justify-between">
            <div className="relative w-full lg:max-w-sm">
              <Search className="pointer-events-none absolute left-3.5 top-1/2 size-4 -translate-y-1/2 text-slate-500" />
              <input
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                maxLength={100}
                placeholder="Search category, channel or scan ID…"
                aria-label="Search scans"
                className="field h-10 pl-10 pr-3"
              />
            </div>
            <SegmentedTabs
              size="sm"
              value={channelFilter}
              onChange={(v) => { setChannelFilter(v); setPage(1); }}
              ariaLabel="Filter by channel"
              options={[{ value: 'All' as const, label: 'All channels' }, ...(Object.keys(CHANNELS) as ChannelType[]).map((c) => ({ value: c, label: CHANNELS[c].short, icon: CHANNELS[c].icon }))]}
            />
          </div>
          <div className="flex flex-wrap items-center gap-2">
            {(['All', ...RISK_TIERS] as const).map((t) => {
              const active = tierFilter === t;
              const style = t === 'All' ? null : tierStyle(t);
              return (
                <button
                  key={t}
                  onClick={() => { setTierFilter(t); setPage(1); }}
                  aria-pressed={active}
                  className={`inline-flex items-center gap-1.5 rounded-full border px-3 py-1 text-xs transition-all duration-200 ${
                    active
                      ? style ? `${style.border} ${style.bg} ${style.text}` : 'border-sky-400/40 bg-sky-400/10 text-sky-200'
                      : 'border-line text-slate-400 hover:border-line-strong hover:text-slate-200'
                  }`}
                >
                  {style && <span className={`size-1.5 rounded-full ${style.dot}`} />}
                  {t === 'All' ? 'All risk levels' : t}
                  <span className="font-mono text-[10px] opacity-70">{t === 'All' ? allTiersCount : tierCounts[t] ?? 0}</span>
                </button>
              );
            })}
            {filtersActive && (
              <button onClick={resetFilters} className="ml-auto inline-flex items-center gap-1 text-xs text-slate-400 transition hover:text-white">
                <FilterX className="size-3.5" /> Clear filters
              </button>
            )}
          </div>
        </div>

        <div className="p-2 sm:p-3" aria-busy={loading}>
          {error ? (
            <div className="p-3">
              <Alert title="Couldn't load your scans" action={<Button size="sm" variant="secondary" onClick={() => setRetry((r) => r + 1)}>Retry</Button>}>{error}</Alert>
            </div>
          ) : loading && !data ? (
            <LoadingState label="Loading scan history…" />
          ) : (
            <div className={loading ? 'opacity-60 transition-opacity' : 'transition-opacity'}>
            <DataTable
              key={`${current}-${tierFilter}-${channelFilter}`}
              rows={pageRows}
              columns={columns}
              rowKey={(s) => s.id}
              onRowClick={(s) => onSelectScan(s.id)}
              mobileTitle={(s) => (
                <div className="min-w-0">
                  <p className="truncate font-medium text-slate-100">{s.detected_category}</p>
                  <p className="font-mono text-[11px] text-slate-500">{s.id}</p>
                </div>
              )}
              empty={
                filtersActive ? (
                  <EmptyState icon={FilterX} title="No scans match these filters" action={<Button variant="secondary" size="sm" onClick={resetFilters}>Clear filters</Button>} />
                ) : (
                  <EmptyState icon={History} title="No scans yet" description="Results from the threat scanner are saved here automatically." action={<Button size="sm" onClick={onNewScan}>Run your first scan</Button>} />
                )
              }
            />
            </div>
          )}
        </div>

        {!error && total > 0 && (
          <div className="border-t border-line p-4">
            <Pagination
              page={current}
              totalPages={totalPages}
              onChange={setPage}
              summary={<>Showing <span className="text-slate-200">{(current - 1) * PAGE_SIZE + 1}–{Math.min(current * PAGE_SIZE, total)}</span> of {total.toLocaleString()}</>}
            />
          </div>
        )}
      </motion.section>
    </motion.div>
  );
};
