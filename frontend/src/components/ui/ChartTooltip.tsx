import React from 'react';

interface TooltipEntry {
  name?: string | number;
  value?: unknown;
  color?: string;
  dataKey?: unknown;
}

interface ChartTooltipProps {
  active?: boolean;
  payload?: ReadonlyArray<TooltipEntry>;
  label?: string | number;
  unit?: string;
}

/** Shared dark tooltip; Recharts injects active/payload/label when passed as `content={<ChartTooltip />}`. */
export const ChartTooltip: React.FC<ChartTooltipProps> = ({ active, payload, label, unit = '' }) => {
  if (!active || !payload?.length) return null;
  return (
    <div className="min-w-36 rounded-xl border border-line-strong bg-ink-900/95 px-3.5 py-2.5 text-xs shadow-2xl backdrop-blur">
      {label !== undefined && label !== '' && <p className="mb-1.5 font-mono text-[11px] text-slate-400">{label}</p>}
      <ul className="space-y-1">
        {payload.map((p) => (
          <li key={String(p.dataKey ?? p.name)} className="flex items-center justify-between gap-4">
            <span className="flex items-center gap-2 text-slate-300">
              <span className="size-2 rounded-full" style={{ background: p.color }} />
              {p.name}
            </span>
            <span className="font-mono font-medium text-white">{String(p.value)}{unit}</span>
          </li>
        ))}
      </ul>
    </div>
  );
};

