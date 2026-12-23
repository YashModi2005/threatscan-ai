import React, { useCallback, useEffect, useState } from 'react';
import { motion } from 'framer-motion';
import { Bar, BarChart, CartesianGrid, Cell, LabelList, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { Activity, Award, Crosshair, Gauge, Globe, RefreshCw, Scale, Target } from 'lucide-react';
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
      description="How well the link model tells phishing links from safe ones, measured on real links that were kept out of training."
      actions={<Button variant="secondary" size="sm" icon={RefreshCw} loading={loading} onClick={load}>Refresh</Button>}
    />
  );

  if (!metrics?.available) {
    return (
      <motion.div variants={stagger} initial="hidden" animate="show" className="space-y-6">
        {header}
        {metrics && !error ? <Alert title="Model not loaded">Run ml_training/train_url_model.py to train it. Until then scans use the rules only.</Alert> : error ? <Alert title="Couldn't load benchmark metrics" action={<Button size="sm" variant="secondary" onClick={load}>Retry</Button>}>{error}</Alert> : <div className="panel"><LoadingState label="Loading evaluation results…" /></div>}
      </motion.div>
    );
  }

  const pct = (v: number) => +(v * 100).toFixed(1);
  const comparison = [
    { name: 'ThreatScan (XGBoost)', value: pct(metrics.accuracy), color: '#34D399' },
    { name: 'Simple model', value: pct(metrics.baseline_logistic_regression.accuracy), color: '#64748B' },
  ];
  const [[safeKept, safeFlagged], [missed, caught]] = metrics.confusion_matrix;
  const outcomes = [
    { label: 'Phishing links caught', value: caught, good: true },
    { label: 'Phishing links missed', value: missed, good: false },
    { label: 'Safe links passed', value: safeKept, good: true },
    { label: 'Safe links wrongly flagged', value: safeFlagged, good: false },
  ];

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
                <p className="text-sm font-semibold">Phishing link detection</p>
                <p className="text-xs text-slate-500">{metrics.test_samples.toLocaleString()} real links tested</p>
              </div>
            </div>
            <div className="grid grid-cols-2 gap-6">
              <div>
                <p className="text-4xl font-semibold text-emerald-300 sm:text-5xl"><AnimatedNumber value={metrics.accuracy * 100} decimals={1} suffix="%" /></p>
                <p className="mt-1 flex items-center gap-1.5 text-[13px] text-slate-400"><Gauge className="size-3.5" /> Accuracy on test links</p>
              </div>
              <div>
                <p className="text-4xl font-semibold text-sky-300 sm:text-5xl"><AnimatedNumber value={metrics.unseen_websites.accuracy * 100} decimals={1} suffix="%" /></p>
                <p className="mt-1 flex items-center gap-1.5 text-[13px] text-slate-400"><Globe className="size-3.5" /> On websites it never saw</p>
              </div>
            </div>
            <p className="text-[13px] leading-relaxed text-slate-400">The second number is the fairer guide to real use, because scammers keep making new websites.</p>
          </div>

          <div className="h-56">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={comparison} layout="vertical" margin={{ top: 0, right: 48, left: 8, bottom: 0 }}>
                <CartesianGrid {...chartGrid} horizontal={false} vertical />
                <XAxis type="number" domain={[0, 100]} {...chartAxis} tickFormatter={(v) => `${v}%`} />
                <YAxis type="category" dataKey="name" {...chartAxis} width={150} tick={{ fill: '#CBD5E1', fontSize: 12 }} />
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
        <ScoreCard label="Precision" value={metrics.precision * 100} icon={Crosshair} color="#38BDF8" caption="Of the links it flags, the share that really are phishing." />
        <ScoreCard label="Recall" value={metrics.recall * 100} icon={Target} color="#A78BFA" caption="Of all phishing links in the test, the share it catches." />
        <ScoreCard label="F1 score" value={metrics.f1_score * 100} icon={Scale} color="#34D399" caption="One score that balances precision and recall." />
      </motion.div>

      <ChartCard title="What happened to each test link" description="Counts from the same test" icon={Activity}>
        <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
          {outcomes.map((o) => (
            <div key={o.label} className="rounded-xl border border-line bg-white/[0.02] p-4">
              <p className={o.good ? 'text-2xl font-semibold text-emerald-300' : 'text-2xl font-semibold text-rose-300'}>{o.value.toLocaleString()}</p>
              <p className="mt-1 text-[13px] text-slate-400">{o.label}</p>
            </div>
          ))}
        </div>
      </ChartCard>
    </motion.div>
  );
};
