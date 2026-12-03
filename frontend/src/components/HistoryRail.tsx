import React, { useState } from 'react';
import { AnimatePresence, motion } from 'framer-motion';
import { Clock, Search, Trash2 } from 'lucide-react';
import type { ScanSummaryItem } from '../types/scan';
import { cn, formatDateTime, tierStyle } from '../lib/ui';
import { ChannelIcon } from './ui/Badges';

interface HistoryRailProps {
  scans: ScanSummaryItem[];
  activeScanId: string | null;
  onSelectScan: (id: string) => void;
  onDeleteScan?: (id: string) => void;
}

/** Compact recent-scan list beside the scanner (xl screens). */
export const HistoryRail: React.FC<HistoryRailProps> = ({ scans, activeScanId, onSelectScan, onDeleteScan }) => {
  const [query, setQuery] = useState('');
  const q = query.toLowerCase();
  const filtered = scans.filter((s) => [s.detected_category, s.channel, s.id].some((v) => v.toLowerCase().includes(q))).slice(0, 30);

  return (
    <aside className="panel sticky top-24 flex max-h-[calc(100vh-8rem)] flex-col overflow-hidden">
      <div className="space-y-3 border-b border-line p-4">
        <h2 className="flex items-center gap-2 text-sm font-semibold"><Clock className="size-4 text-slate-500" /> Recent scans</h2>
        <div className="relative">
          <Search className="pointer-events-none absolute left-3 top-1/2 size-3.5 -translate-y-1/2 text-slate-500" />
          <input value={query} onChange={(e) => setQuery(e.target.value)} placeholder="Filter…" aria-label="Filter recent scans" className="field h-9 pl-8 pr-3 text-[13px]" />
        </div>
      </div>
      <ul className="flex-1 space-y-1 overflow-y-auto p-2">
        <AnimatePresence initial={false}>
          {filtered.map((scan) => {
            const t = tierStyle(scan.risk_tier);
            const active = scan.id === activeScanId;
            return (
              <motion.li key={scan.id} layout initial={{ opacity: 0, x: -8 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0, height: 0 }}>
                <div
                  role="button"
                  tabIndex={0}
                  onClick={() => onSelectScan(scan.id)}
                  onKeyDown={(e) => { if (e.key === 'Enter') onSelectScan(scan.id); }}
                  className={cn(
                    'group flex cursor-pointer items-center gap-3 rounded-xl border p-2.5 transition-colors',
                    active ? 'border-sky-400/40 bg-sky-400/[0.08]' : 'border-transparent hover:border-line hover:bg-white/[0.03]',
                  )}
                >
                  <ChannelIcon channel={scan.channel} className="size-8" />
                  <div className="min-w-0 flex-1">
                    <p className="truncate text-[13px] font-medium text-slate-100">{scan.detected_category}</p>
                    <p className="font-mono text-[10.5px] text-slate-500">{formatDateTime(scan.created_at)}</p>
                  </div>
                  <span className={cn('font-mono text-xs font-semibold tabular-nums', t.text)}>{Math.round(scan.risk_score)}</span>
                  {onDeleteScan && (
                    <button
                      type="button"
                      onClick={(e) => { e.stopPropagation(); onDeleteScan(scan.id); }}
                      className="rounded-md p-1 text-slate-500 opacity-0 transition hover:bg-rose-500/10 hover:text-rose-300 focus:opacity-100 group-hover:opacity-100"
                      aria-label={`Delete scan ${scan.id}`}
                    >
                      <Trash2 className="size-3.5" />
                    </button>
                  )}
                </div>
              </motion.li>
            );
          })}
        </AnimatePresence>
        {filtered.length === 0 && <li className="px-3 py-10 text-center text-xs text-slate-500">{scans.length ? 'No matching scans' : 'Your scans will appear here'}</li>}
      </ul>
    </aside>
  );
};
