import React, { useCallback, useEffect, useState } from 'react';
import { motion } from 'framer-motion';
import { Bar, BarChart, CartesianGrid, Cell, LabelList, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { Activity, Award, Crosshair, Database, Gauge, RefreshCw, Scale, Target, Zap } from 'lucide-react';
import type { BenchmarkMetrics } from '../types/scan';
import { api } from '../services/api';
import { errorMessage } from '../lib/ui';
import { fadeUp, stagger } from '../lib/motion';
import { PageHeader } from './ui/PageHeader';
import { ChartCard, IconTile } from './ui/Cards';
import { AnimatedNumber } from './ui/AnimatedNumber';
import { ChartTooltip } from './ui/ChartTooltip';
import { chartAxis, chartGrid } from '../lib/ui';
import { Alert, LoadingState } from './ui/States';
import { Button } from './ui/Button';

const R = 40;
const C = 2 * Math.PI * R;

const Ring: React.FC<{ value: number; color: string }> = ({ value, color }) => (
  <svg viewBox="0 0 100 100" className="size-24 -rotate-90">
    <circle cx="50" cy="50" r={R} fill="none" stroke="rgba(148,163,184,0.1)" strokeWidth="8" />
    <motion.circle
      cx="50" cy="50" r={R} fill="none" stroke={color} strokeWidth="8" strokeLinecap="round" strokeDasharray={C}
      initial={{ strokeDashoffset: C }}
      whileInView={{ strokeDashoffset: C * (1 - value / 100) }}
      viewport={{ once: true }}
      transition={{ duration: 1.3, ease: [0.16, 1, 0.3, 1] }}
    />
  </svg>
);

const ScoreCard: React.FC<{ label: string; value: number; icon: React.ComponentProps<typeof IconTile>['icon']; color: string; caption: string }> = ({ label, value, icon, color, caption }) => (
  <motion.div variants={fadeUp} className="panel panel-interactive group flex items-center gap-5 p-5 md:flex-col md:text-center xl:flex-row xl:text-left">
    <div className="relative shrink-0">
      <Ring value={value} color={color} />
      <span className="absolute inset-0 flex items-center justify-center text-lg font-semibold text-white">
        <AnimatedNumber value={value} decimals={1} suffix="%" />
      </span>
    </div>
    <div className="min-w-0 space-y-1.5">
      <div className="flex items-center gap-2 md:justify-center xl:justify-start">
        <IconTile icon={icon} tone="slate" className="size-7 rounded-lg [&_svg]:size-3.5" />
        <p className="text-sm font-semibold">{label}</p>
      </div>
      <p className="text-[13px] leading-relaxed text-slate-400">{caption}</p>
    </div>
  </motion.div>
);

export const BenchmarkView: React.FC = () => {
  const [metrics, setMetrics] = useState<BenchmarkMetrics | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const load = useCallback(() => {
    setLoading(true);
    setError(null);
    api.getBenchmarkMetrics()
      .then(setMetrics)
      .catch((err) => setError(errorMessage(err, 'Failed to fetch benchmark metrics')))
      .finally(() => setLoading(false));
  }, []);

  useEffect(load, [load]);

  const header = (
    <PageHeader
      eyebrow="Model evaluation"
      icon={Activity}
      title="ML benchmarks"
      description="How the ThreatScan detection engine performs on newly registered (zero-day) attack domains, compared with a static blocklist baseline."
      actions={<Button variant="secondary" size="sm" icon={RefreshCw} loading={loading} onClick={load}>Refresh</Button>}
    />
  );

  if (!metrics) {
    return (
      <motion.div variants={stagger} initial="hidden" animate="show" className="space-y-6">
        {header}
        {error ? <Alert title="Couldn't load benchmark metrics" action={<Button size="sm" variant="secondary" onClick={load}>Retry</Button>}>{error}</Alert> : <div className="panel"><LoadingState label="Loading evaluation results…" /></div>}
      </motion.div>
    );
  }

  const comparison = [
    { name: 'ThreatScan ML', value: metrics.zero_day_ml_accuracy, color: '#34D399' },
    { name: 'Static blocklist', value: metrics.blocklist_baseline_accuracy, color: '#64748B' },
  ];
  const caughtPer100 = Math.round(metrics.recall * 100);

  return (
    <motion.div variants={stagger} initial="hidden" animate="show" className="space-y-6">
      {header}

      {/* Headline comparison */}
      <motion.section variants={fadeUp} className="panel relative overflow-hidden p-6 sm:p-8">
        <div aria-hidden className="pointer-events-none absolute -right-28 -top-28 size-96 bg-[radial-gradient(closest-side,rgb(52_211_153/0.12),transparent)]" />
        <div className="relative grid gap-8 xl:grid-cols-[1fr_1.2fr] xl:items-center">
          <div className="space-y-6">
            <div className="flex items-center gap-3">
              <IconTile icon={Award} tone="emerald" />
              <div>
                <p className="text-sm font-semibold">Zero-day detection</p>
                <p className="text-xs text-slate-500">{metrics.total_zero_day_domains_evaluated.toLocaleString()} labelled domains evaluated</p>
              </div>
            </div>
            <div className="grid grid-cols-2 gap-6">
              <div>
                <p className="text-4xl font-semibold text-emerald-300 sm:text-5xl"><AnimatedNumber value={metrics.zero_day_ml_accuracy} decimals={1} suffix="%" /></p>
                <p className="mt-1 flex items-center gap-1.5 text-[13px] text-slate-400"><Gauge className="size-3.5" /> ML accuracy</p>
              </div>
              <div>
                <p className="text-4xl font-semibold text-slate-400 sm:text-5xl"><AnimatedNumber value={metrics.blocklist_baseline_accuracy} decimals={1} suffix="%" /></p>
                <p className="mt-1 flex items-center gap-1.5 text-[13px] text-slate-400"><Database className="size-3.5" /> Blocklist baseline</p>
              </div>
            </div>
            <div className="inline-flex items-center gap-3 rounded-xl border border-sky-400/30 bg-sky-400/10 px-4 py-3">
              <Zap className="size-5 text-sky-300" />
              <div>
                <p className="text-xl font-semibold text-sky-200"><AnimatedNumber value={metrics.zero_day_detection_lift} decimals={1} prefix="+" suffix=" pts" /></p>
                <p className="text-xs text-slate-400">Detection improvement over blocklist</p>
              </div>
            </div>
          </div>

          <div className="h-56">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={comparison} layout="vertical" margin={{ top: 0, right: 48, left: 8, bottom: 0 }}>
                <CartesianGrid {...chartGrid} horizontal={false} vertical />
                <XAxis type="number" domain={[0, 100]} {...chartAxis} tickFormatter={(v) => `${v}%`} />
                <YAxis type="category" dataKey="name" {...chartAxis} width={110} tick={{ fill: '#CBD5E1', fontSize: 12 }} />
                <Tooltip content={<ChartTooltip unit="%" />} cursor={{ fill: 'rgba(148,163,184,0.06)' }} />
                <Bar dataKey="value" name="Accuracy" radius={[0, 8, 8, 0]} barSize={34} animationDuration={1100}>
                  {comparison.map((c) => <Cell key={c.name} fill={c.color} />)}
                  <LabelList dataKey="value" position="right" formatter={(v) => `${v}%`} fill="#E2E8F0" fontSize={12} />
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </motion.section>

      {/* Classification metrics */}
      <motion.div variants={stagger} className="grid gap-4 md:grid-cols-3">
        <ScoreCard label="Precision" value={metrics.precision * 100} icon={Crosshair} color="#38BDF8" caption="Share of flagged items that were genuinely malicious." />
        <ScoreCard label="Recall" value={metrics.recall * 100} icon={Target} color="#A78BFA" caption={`Catches about ${caughtPer100} of every 100 zero-day attacks in the evaluation set.`} />
        <ScoreCard label="F1 score" value={metrics.f1_score * 100} icon={Scale} color="#34D399" caption="Harmonic mean of precision and recall." />
      </motion.div>

      <ChartCard title="Metric overview" description="All evaluation metrics on a common 0–100 scale" icon={Activity}>
        <div className="h-64">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart
              data={[
                { name: 'Accuracy', value: metrics.zero_day_ml_accuracy },
                { name: 'Precision', value: +(metrics.precision * 100).toFixed(1) },
                { name: 'Recall', value: +(metrics.recall * 100).toFixed(1) },
                { name: 'F1', value: +(metrics.f1_score * 100).toFixed(1) },
                { name: 'Blocklist', value: metrics.blocklist_baseline_accuracy },
              ]}
              margin={{ top: 16, right: 8, left: -20, bottom: 0 }}
            >
              <defs>
                <linearGradient id="bench-bar" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="0%" stopColor="#38BDF8" />
                  <stop offset="100%" stopColor="#2563EB" stopOpacity={0.6} />
                </linearGradient>
              </defs>
              <CartesianGrid {...chartGrid} />
              <XAxis dataKey="name" {...chartAxis} />
              <YAxis domain={[0, 100]} {...chartAxis} />
              <Tooltip content={<ChartTooltip unit="%" />} cursor={{ fill: 'rgba(148,163,184,0.06)' }} />
              <Bar dataKey="value" name="Score" radius={[8, 8, 0, 0]} maxBarSize={56}>
                {['a', 'p', 'r', 'f', 'b'].map((k, i) => <Cell key={k} fill={i === 4 ? '#475569' : 'url(#bench-bar)'} />)}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>
      </ChartCard>
    </motion.div>
  );
};
