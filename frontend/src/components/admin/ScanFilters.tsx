import React from 'react';
import { Search } from 'lucide-react';
import type { ChannelType } from '../../types/scan';
import { CHANNELS, RISK_TIERS } from '../../lib/ui';
import { SegmentedTabs } from '../ui/SegmentedTabs';

export interface ScanFilterState {
  channel: string;
  risk: string;
  search: string;
}

/** Channel / risk / keyword filters shared by the admin scan lists. Values use 'all' for no filter, as the API expects. */
export const ScanFilters: React.FC<{ value: ScanFilterState; onChange: (v: ScanFilterState) => void; placeholder?: string }> = ({ value, onChange, placeholder = 'Search payload content…' }) => (
  <div className="flex flex-col gap-3 xl:flex-row xl:items-center xl:justify-between">
    <div className="flex flex-col gap-2 sm:flex-row sm:flex-wrap">
      <SegmentedTabs
        size="sm"
        value={value.channel}
        onChange={(channel) => onChange({ ...value, channel })}
        ariaLabel="Filter by channel"
        options={[{ value: 'all', label: 'All channels' }, ...(Object.keys(CHANNELS) as ChannelType[]).map((c) => ({ value: c as string, label: CHANNELS[c].short, icon: CHANNELS[c].icon }))]}
      />
      <SegmentedTabs
        size="sm"
        value={value.risk}
        onChange={(risk) => onChange({ ...value, risk })}
        ariaLabel="Filter by risk"
        options={[{ value: 'all', label: 'All risk' }, ...RISK_TIERS.map((t) => ({ value: t as string, label: t }))]}
      />
    </div>
    <div className="relative w-full xl:w-72">
      <Search className="pointer-events-none absolute left-3 top-1/2 size-4 -translate-y-1/2 text-slate-500" />
      <input value={value.search} onChange={(e) => onChange({ ...value, search: e.target.value })} placeholder={placeholder} aria-label="Search scans" className="field h-9 pl-9 pr-3 text-[13px]" />
    </div>
  </div>
);
