import React, { useEffect, useMemo, useState } from 'react';
import { motion } from 'framer-motion';
import { Area, AreaChart, Bar, BarChart, CartesianGrid, Cell, Pie, PieChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { ArrowRight, Bot, ChevronRight, Cpu, History, PieChart as PieIcon, ScanLine, ShieldAlert, ShieldCheck, TrendingUp, Radar } from 'lucide-react';
import type { BenchmarkMetrics, ChannelType, RiskTier, ScanStats, ScanSummaryItem, User } from '../types/scan';
import { api } from '../services/api';
import { CHANNELS, errorMessage, formatDateTime, RISK_TIERS, tierStyle } from '../lib/ui';
import { fadeUp, stagger } from '../lib/motion';
import type { NavView } from './layout/nav';
import { StatCard, ChartCard } from './ui/Cards';
import { Button } from './ui/Button';
import { DataTable, type Column } from './ui/DataTable';
import { ChannelBadge, RiskBadge } from './ui/Badges';
import { ChartTooltip } from './ui/ChartTooltip';
import { chartAxis, chartGrid } from '../lib/ui';
import { EmptyState, LoadingState } from './ui/States';

interface DashboardViewProps {
  user: User;
  /** Latest scans for the "Recent scans" table. */
  recentScans: ScanSummaryItem[];
  recentLoading: boolean;
  /** Bumped after a scan is created or deleted, so the totals refetch. */
  refreshKey: number;
  onSelectScan: (scanId: string) => void;
  onNavigate: (view: NavView) => void;
}

const DAYS = 14;
const EMPTY_TIERS: Record<RiskTier, number> = { Critical: 0, High: 0, Medium: 0, Low: 0 };
const EMPTY_CHANNELS: Record<ChannelType, number> = { email: 0, sms: 0, whatsapp: 0, qr: 0 };

/** Server day keys are YYYY-MM-DD in the browser's timezone; format them for the axis without a UTC shift. */
const dayLabel = (iso: string) => {
  const [y, m, d] = iso.split('-').map(Number);
  return new Date(y, m - 1, d).toLocaleDateString(undefined, { month: 'short', day: 'numeric' });
};

const greeting = () => {
  const h = new Date().getHours();
  return h < 12 ? 'Good morning' : h < 18 ? 'Good afternoon' : 'Good evening';
};

export const DashboardView: React.FC<DashboardViewProps> = ({ user, recentScans, recentLoading, refreshKey, onSelectScan, onNavigate }) => {
  const [metrics, setMetrics] = useState<BenchmarkMetrics | null>(null);
  const [metricsLoading, setMetricsLoading] = useState(true);
  const [summary, setSummary] = useState<ScanStats | null>(null);
  const [statsError, setStatsError] = useState<string | null>(null);

  useEffect(() => {
    api.getBenchmarkMetrics().then(setMetrics).catch(() => setMetrics(null)).finally(() => setMetricsLoading(false));
  }, []);

  // Totals and charts are computed by the server over ALL of the user's scans
  useEffect(() => {
    let cancelled = false;
    setStatsError(null);
    api.getScanStats(DAYS)
      .then((s) => { if (!cancelled) setSummary(s); })
      .catch((err) => { if (!cancelled) setStatsError(errorMessage(err, 'Could not load your statistics.')); });
    return () => { cancelled = true; };
  }, [refreshKey]);

  const scansLoading = !summary && !statsError;
  const total = summary?.total ?? 0;
  const stats = useMemo(() => {
    const byTier = { ...EMPTY_TIERS, ...(summary?.by_tier ?? EMPTY_TIERS) };
    const byChannel = { ...EMPTY_CHANNELS, ...(summary?.by_channel ?? EMPTY_CHANNELS) };
    return { byTier, byChannel, threats: byTier.Critical + byTier.High, avg: summary?.average_risk ?? 0 };
  }, [summary]);

  const timeline = useMemo(() => (summary?.timeline ?? []).map((p) => ({ ...p, date: dayLabel(p.date) })), [summary]);
  const timelineHasData = timeline.some((d) => d.high + d.medium + d.low > 0);
  const distribution = RISK_TIERS.map((t) => ({ name: t, value: stats.byTier[t], color: tierStyle(t).color })).filter((d) => d.value > 0);
  const channelData = (Object.keys(CHANNELS) as ChannelType[]).map((c) => ({ name: CHANNELS[c].short, value: stats.byChannel[c] }));
  const firstName = user.display_name?.split(' ')[0] || 'analyst';

  const columns: Column<ScanSummaryItem>[] = [
    { key: 'channel', header: 'Channel', render: (s) => <ChannelBadge channel={s.channel} />, hideOnMobile: true },
    { key: 'category', header: 'Category', render: (s) => <span className="font-medium text-slate-100">{s.detected_category}</span>, className: 'max-w-64 truncate', hideOnMobile: true },
    { key: 'tier', header: 'Verdict', render: (s) => <RiskBadge tier={s.risk_tier} score={s.risk_score} /> },
    { key: 'date', header: 'Scanned', render: (s) => <span className="font-mono text-xs text-slate-400">{formatDateTime(s.created_at)}</span> },
    { key: 'go', header: '', align: 'right', hideOnMobile: true, render: () => <ChevronRight className="ml-auto size-4 text-slate-600 transition group-hover:translate-x-0.5 group-hover:text-sky-300" /> },
  ];

  return (
    <motion.div variants={stagger} initial="hidden" animate="show" className="space-y-6">
      {/* Welcome */}
      <motion.section variants={fadeUp} className="panel relative overflow-hidden p-6 sm:p-8">
        <div aria-hidden className="pointer-events-none absolute -right-32 -top-32 size-96 bg-[radial-gradient(closest-side,rgb(14_165_233/0.18),transparent)]" />
        <div aria-hidden className="grid-backdrop pointer-events-none absolute inset-0 opacity-60 [mask-image:linear-gradient(to_left,black,transparent_60%)]" />
        <div className="relative flex flex-col gap-6 lg:flex-row lg:items-center lg:justify-between">
          <div className="space-y-2">
            <p className="eyebrow">{greeting()}</p>
            <h1 className="text-2xl font-semibold sm:text-3xl">Welcome back, {firstName}</h1>
            <p className="max-w-xl text-sm text-slate-400">
              {scansLoading ? 'Loading your scan history…' : statsError ? statsError : total
                ? <>You've analyzed <span className="text-white">{total.toLocaleString()}</span> payload{total === 1 ? '' : 's'}; <span className="text-rose-300">{stats.threats.toLocaleString()}</span> came back high or critical risk.</>
                : 'You haven\'t scanned anything yet. Paste a suspicious email, SMS, WhatsApp message or QR code to get started.'}
            </p>
          </div>
          <div className="flex flex-wrap gap-2">
            <Button icon={ScanLine} onClick={() => onNavigate('scan')}>New scan</Button>
            <Button variant="secondary" icon={Bot} onClick={() => onNavigate('assistant')}>Ask AI copilot</Button>
          </div>
        </div>
      </motion.section>

      {/* KPIs */}
      <motion.div variants={stagger} className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <StatCard label="Total scans" value={summary ? total : null} icon={ScanLine} tone="sky" loading={scansLoading} hint="Across all four channels" onClick={() => onNavigate('history')} />
        <StatCard label="Threats detected" value={summary ? stats.threats : null} icon={ShieldAlert} tone="rose" loading={scansLoading} hint="High or critical verdicts" />
        <StatCard label="Average risk score" value={total ? stats.avg : null} decimals={1} icon={Radar} tone="amber" loading={scansLoading} hint="Mean of your scan scores" />
        <StatCard
          label="Link model accuracy"
          value={metrics?.available ? metrics.accuracy * 100 : null}
          decimals={1}
          suffix="%"
          icon={Cpu}
          tone="emerald"
          loading={metricsLoading}
          hint={metrics?.available ? `Tested on ${metrics.test_samples.toLocaleString()} real links` : 'Model not loaded'}
          onClick={() => onNavigate('benchmark')}
        />
      </motion.div>

      {/* Charts */}
      <div className="grid gap-6 lg:grid-cols-3">
        <ChartCard
          title="Threat detection timeline"
          description={`Your scans by risk level, last ${DAYS} days`}
          icon={TrendingUp}
          className="lg:col-span-2"
          action={<Button variant="ghost" size="sm" iconRight={ArrowRight} onClick={() => onNavigate('trends')}>30-day trends</Button>}
        >
          {timelineHasData ? (
            <div className="h-72">
              <ResponsiveContainer width="100%" height="100%">
                <AreaChart data={timeline} margin={{ top: 8, right: 8, left: -24, bottom: 0 }}>
                  <defs>
                    {(['high', 'medium', 'low'] as const).map((k) => {
                      const c = tierStyle(k === 'high' ? 'High' : k === 'medium' ? 'Medium' : 'Low').color;
                      return (
                        <linearGradient key={k} id={`dash-${k}`} x1="0" y1="0" x2="0" y2="1">
                          <stop offset="0%" stopColor={c} stopOpacity={0.35} />
                          <stop offset="100%" stopColor={c} stopOpacity={0} />
                        </linearGradient>
                      );
                    })}
                  </defs>
                  <CartesianGrid {...chartGrid} />
                  <XAxis dataKey="date" {...chartAxis} interval="preserveStartEnd" minTickGap={24} />
                  <YAxis {...chartAxis} allowDecimals={false} />
                  <Tooltip content={<ChartTooltip />} cursor={{ stroke: 'rgba(148,163,184,0.25)' }} />
                  <Area type="monotone" dataKey="high" name="High / critical" stackId="1" stroke={tierStyle('High').color} strokeWidth={2} fill="url(#dash-high)" />
                  <Area type="monotone" dataKey="medium" name="Medium" stackId="1" stroke={tierStyle('Medium').color} strokeWidth={2} fill="url(#dash-medium)" />
                  <Area type="monotone" dataKey="low" name="Low" stackId="1" stroke={tierStyle('Low').color} strokeWidth={2} fill="url(#dash-low)" />
                </AreaChart>
              </ResponsiveContainer>
            </div>
          ) : (
            <EmptyState icon={TrendingUp} title="No scans in the last two weeks" description="Your daily activity will chart here as you scan." className="h-72" />
          )}
        </ChartCard>

        <ChartCard title="Risk distribution" description="Verdicts across all your scans" icon={PieIcon}>
          {distribution.length ? (
            <div className="flex h-full flex-col">
              <div className="relative h-48">
                <ResponsiveContainer width="100%" height="100%">
                  <PieChart>
                    <Pie data={distribution} dataKey="value" nameKey="name" innerRadius={58} outerRadius={80} paddingAngle={3} stroke="none" animationDuration={900}>
                      {distribution.map((d) => <Cell key={d.name} fill={d.color} />)}
                    </Pie>
                    <Tooltip content={<ChartTooltip />} />
                  </PieChart>
                </ResponsiveContainer>
                <div className="pointer-events-none absolute inset-0 flex flex-col items-center justify-center">
                  <span className="text-2xl font-semibold text-white">{total.toLocaleString()}</span>
                  <span className="text-[11px] text-slate-500">scans</span>
                </div>
              </div>
              <ul className="mt-4 space-y-2">
                {RISK_TIERS.map((tier) => {
                  const pct = total ? (stats.byTier[tier] / total) * 100 : 0;
                  return (
                    <li key={tier} className="space-y-1">
                      <div className="flex items-center justify-between text-[13px]">
                        <span className="flex items-center gap-2 text-slate-300"><span className="size-2 rounded-full" style={{ background: tierStyle(tier).color }} />{tier}</span>
                        <span className="font-mono text-slate-400">{stats.byTier[tier]} <span className="text-slate-600">· {pct.toFixed(0)}%</span></span>
                      </div>
                      <div className="h-1 overflow-hidden rounded-full bg-white/5">
                        <motion.div className="h-full rounded-full" style={{ background: tierStyle(tier).color }} initial={{ width: 0 }} animate={{ width: `${pct}%` }} transition={{ duration: 0.9, delay: 0.3 }} />
                      </div>
                    </li>
                  );
                })}
              </ul>
            </div>
          ) : (
            <EmptyState icon={PieIcon} title="No verdicts yet" description="Run a scan to see how risk is distributed." className="h-full" />
          )}
        </ChartCard>
      </div>

      <div className="grid gap-6 lg:grid-cols-3">
        {/* Quick actions + channel mix */}
        <motion.section variants={fadeUp} className="panel space-y-5 p-5 sm:p-6">
          <div>
            <h2 className="text-[15px] font-semibold">Quick actions</h2>
            <p className="mt-1 text-[13px] text-slate-400">Jump into the tools you use most</p>
          </div>
          <div className="grid grid-cols-2 gap-2.5">
            {[
              { label: 'Scan a message', icon: ScanLine, view: 'scan' as const },
              { label: 'Scan history', icon: History, view: 'history' as const },
              { label: 'AI copilot', icon: Bot, view: 'assistant' as const },
              { label: 'ML benchmarks', icon: ShieldCheck, view: 'benchmark' as const },
            ].map((a) => (
              <button key={a.label} onClick={() => onNavigate(a.view)} className="group flex flex-col items-start gap-3 rounded-xl border border-line bg-white/[0.02] p-3.5 text-left transition-all duration-200 hover:-translate-y-0.5 hover:border-sky-400/35 hover:bg-sky-400/[0.05]">
                <a.icon className="size-5 text-sky-300 transition-transform duration-300 group-hover:scale-110" />
                <span className="text-[13px] font-medium text-slate-200">{a.label}</span>
              </button>
            ))}
          </div>
          <div>
            <p className="mb-2 text-[13px] font-medium text-slate-400">Scans by channel</p>
            <div className="h-36">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={channelData} margin={{ top: 4, right: 4, left: -28, bottom: 0 }}>
                  <CartesianGrid {...chartGrid} />
                  <XAxis dataKey="name" {...chartAxis} />
                  <YAxis {...chartAxis} allowDecimals={false} />
                  <Tooltip content={<ChartTooltip />} cursor={{ fill: 'rgba(148,163,184,0.06)' }} />
                  <Bar dataKey="value" name="Scans" fill="#38BDF8" radius={[6, 6, 0, 0]} maxBarSize={36} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>
        </motion.section>

        {/* Recent scans */}
        <motion.section variants={fadeUp} className="panel p-5 sm:p-6 lg:col-span-2">
          <header className="mb-4 flex items-center justify-between gap-3">
            <div>
              <h2 className="text-[15px] font-semibold">Recent scans</h2>
              <p className="mt-1 text-[13px] text-slate-400">Your latest analyzed payloads</p>
            </div>
            <Button variant="ghost" size="sm" iconRight={ArrowRight} onClick={() => onNavigate('history')}>View all</Button>
          </header>
          {recentLoading && !recentScans.length ? <LoadingState label="Loading recent scans…" /> : <DataTable
            rows={recentScans.slice(0, 6)}
            columns={columns}
            rowKey={(s) => s.id}
            onRowClick={(s) => onSelectScan(s.id)}
            mobileTitle={(s) => (
              <div className="flex items-center justify-between gap-2">
                <span className="truncate font-medium text-slate-100">{s.detected_category}</span>
                <ChannelBadge channel={s.channel} />
              </div>
            )}
            empty={<EmptyState icon={ScanLine} title="No scans yet" description="Your most recent results will show up here." action={<Button size="sm" onClick={() => onNavigate('scan')}>Run your first scan</Button>} />}
          />}
        </motion.section>
      </div>
    </motion.div>
  );
};
