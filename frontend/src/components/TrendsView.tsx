import React, { useCallback, useEffect, useState } from 'react';
import { motion } from 'framer-motion';
import { Area, Bar, BarChart, CartesianGrid, ComposedChart, Legend, Line, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { AlertTriangle, BarChart3, Info, RefreshCw, ShieldAlert, ShieldCheck, TrendingUp, Activity } from 'lucide-react';
import type { TrendPoint } from '../types/scan';
import { api } from '../services/api';
import { errorMessage, tierStyle } from '../lib/ui';
import { stagger } from '../lib/motion';
import { PageHeader } from './ui/PageHeader';
import { StatCard, ChartCard } from './ui/Cards';
import { ChartTooltip } from './ui/ChartTooltip';
import { chartAxis, chartGrid } from '../lib/ui';
import { Alert, EmptyState, LoadingState } from './ui/States';
import { Button } from './ui/Button';

const HIGH = tierStyle('High').color;
const MED = tierStyle('Medium').color;
const LOW = tierStyle('Low').color;

const legend = { wrapperStyle: { fontSize: 12, color: '#94A3B8', paddingTop: 8 }, iconType: 'circle' as const, iconSize: 8 };

export const TrendsView: React.FC = () => {
  const [trends, setTrends] = useState<TrendPoint[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const load = useCallback(() => {
    setLoading(true);
    setError(null);
    api.getTrends()
      .then(setTrends)
      .catch((err) => setError(errorMessage(err, 'Failed to fetch trends')))
      .finally(() => setLoading(false));
  }, []);

  useEffect(load, [load]);

  const sum = (k: keyof Omit<TrendPoint, 'date'>) => trends.reduce((a, t) => a + t[k], 0);
  const total = sum('total');
  const high = sum('high');
  const medium = sum('medium');
  const low = sum('low');
  const pct = (n: number) => (total ? `${((n / total) * 100).toFixed(0)}% of volume` : '—');

  return (
    <motion.div variants={stagger} initial="hidden" animate="show" className="space-y-6">
      <PageHeader
        eyebrow="Threat intelligence"
        icon={TrendingUp}
        title="Threat trends"
        description="Your scan volume and risk mix over the last 30 days, aggregated by day."
        actions={<Button variant="secondary" size="sm" icon={RefreshCw} loading={loading} onClick={load}>Refresh</Button>}
      />

      {error && <Alert title="Couldn't load trends" action={<Button size="sm" variant="secondary" onClick={load}>Retry</Button>}>{error}</Alert>}

      {loading && !trends.length ? (
        <div className="panel"><LoadingState label="Loading threat trends…" /></div>
      ) : !error && total === 0 ? (
        <div className="panel">
          <EmptyState icon={TrendingUp} title="No scans in the last 30 days" description="Daily volume and risk mix will chart here as you scan messages." />
        </div>
      ) : (
        <>
          <motion.div variants={stagger} className="grid grid-cols-2 gap-4 xl:grid-cols-4">
            <StatCard label="Total scans" value={total} icon={Activity} tone="sky" hint={`${trends.length} days in range`} />
            <StatCard label="High-risk" value={high} icon={ShieldAlert} tone="rose" hint={pct(high)} />
            <StatCard label="Medium-risk" value={medium} icon={AlertTriangle} tone="amber" hint={pct(medium)} />
            <StatCard label="Low-risk" value={low} icon={ShieldCheck} tone="emerald" hint={pct(low)} />
          </motion.div>

          <ChartCard title="Threat volume" description="Daily scans by risk level, with total volume" icon={TrendingUp}>
            <div className="h-80">
              <ResponsiveContainer width="100%" height="100%">
                <ComposedChart data={trends} margin={{ top: 8, right: 8, left: -20, bottom: 0 }}>
                  <defs>
                    {[['t-high', HIGH], ['t-med', MED], ['t-low', LOW]].map(([id, c]) => (
                      <linearGradient key={id} id={id} x1="0" y1="0" x2="0" y2="1">
                        <stop offset="0%" stopColor={c} stopOpacity={0.3} />
                        <stop offset="100%" stopColor={c} stopOpacity={0} />
                      </linearGradient>
                    ))}
                  </defs>
                  <CartesianGrid {...chartGrid} />
                  <XAxis dataKey="date" {...chartAxis} />
                  <YAxis {...chartAxis} allowDecimals={false} />
                  <Tooltip content={<ChartTooltip />} cursor={{ stroke: 'rgba(148,163,184,0.25)' }} />
                  <Legend {...legend} />
                  <Area type="monotone" dataKey="high" name="High" stroke={HIGH} strokeWidth={2} fill="url(#t-high)" />
                  <Area type="monotone" dataKey="medium" name="Medium" stroke={MED} strokeWidth={2} fill="url(#t-med)" />
                  <Area type="monotone" dataKey="low" name="Low" stroke={LOW} strokeWidth={2} fill="url(#t-low)" />
                  <Line type="monotone" dataKey="total" name="Total" stroke="#38BDF8" strokeWidth={2} strokeDasharray="4 4" dot={false} />
                </ComposedChart>
              </ResponsiveContainer>
            </div>
          </ChartCard>

          <div className="grid gap-6 lg:grid-cols-3">
            <ChartCard title="Daily risk distribution" description="Stacked verdict counts per day" icon={BarChart3} className="lg:col-span-2">
              <div className="h-72">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={trends} margin={{ top: 8, right: 8, left: -20, bottom: 0 }}>
                    <CartesianGrid {...chartGrid} />
                    <XAxis dataKey="date" {...chartAxis} />
                    <YAxis {...chartAxis} allowDecimals={false} />
                    <Tooltip content={<ChartTooltip />} cursor={{ fill: 'rgba(148,163,184,0.06)' }} />
                    <Legend {...legend} />
                    <Bar dataKey="low" name="Low" stackId="r" fill={LOW} maxBarSize={44} />
                    <Bar dataKey="medium" name="Medium" stackId="r" fill={MED} maxBarSize={44} />
                    <Bar dataKey="high" name="High" stackId="r" fill={HIGH} radius={[6, 6, 0, 0]} maxBarSize={44} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </ChartCard>

            <ChartCard title="Risk mix" description="Share of total volume" icon={Info}>
              <div className="space-y-5 pt-2">
                {[['High', high, HIGH], ['Medium', medium, MED], ['Low', low, LOW]].map(([label, value, color], i) => {
                  const share = total ? (Number(value) / total) * 100 : 0;
                  return (
                    <div key={String(label)} className="space-y-2">
                      <div className="flex items-baseline justify-between">
                        <span className="text-[13px] text-slate-300">{label}</span>
                        <span className="font-mono text-sm text-white">{share.toFixed(1)}%</span>
                      </div>
                      <div className="h-2 overflow-hidden rounded-full bg-white/5">
                        <motion.div className="h-full rounded-full" style={{ background: String(color) }} initial={{ width: 0 }} animate={{ width: `${share}%` }} transition={{ duration: 1, delay: 0.2 + i * 0.12, ease: [0.16, 1, 0.3, 1] }} />
                      </div>
                      <p className="font-mono text-[11px] text-slate-500">{Number(value).toLocaleString()} scans</p>
                    </div>
                  );
                })}
              </div>
            </ChartCard>
          </div>
        </>
      )}
    </motion.div>
  );
};
