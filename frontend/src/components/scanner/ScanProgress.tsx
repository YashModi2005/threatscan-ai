import React, { useEffect, useState } from 'react';
import { motion } from 'framer-motion';
import { Binary, BrainCircuit, CalendarClock, FingerprintPattern, Link2, Mail, QrCode, type LucideIcon } from 'lucide-react';
import type { ChannelType } from '../../types/scan';
import { channelMeta } from '../../lib/ui';
import { fadeUp, stagger } from '../../lib/motion';

interface Stage { icon: LucideIcon; label: string; detail: string }

const COMMON: Stage[] = [
  { icon: Link2, label: 'URL extraction', detail: 'Pulling links and display text from the payload' },
  { icon: Binary, label: 'Shannon entropy analysis', detail: 'Scoring character randomness in each domain' },
  { icon: CalendarClock, label: 'ICANN RDAP domain-age lookup', detail: 'Checking when each domain was registered' },
  { icon: BrainCircuit, label: 'ML threat classification', detail: 'XGBoost URL model fused with text intent' },
  { icon: FingerprintPattern, label: 'Risk factor attribution', detail: 'Computing SHAP weights for the verdict' },
];

const stagesFor = (channel: ChannelType): Stage[] => {
  if (channel === 'email') return [{ icon: Mail, label: 'Header parsing', detail: 'SPF, DMARC, Reply-To and Return-Path checks' }, ...COMMON];
  if (channel === 'qr') return [{ icon: QrCode, label: 'QR decoding', detail: 'OpenCV binarisation and PyZbar matrix decode' }, ...COMMON];
  return COMMON;
};

/**
 * Shown while POST /scans is in flight. The server runs these stages inside one request and reports
 * no per-stage progress, so nothing is marked complete here — the result screen replaces this view
 * only when the real response arrives.
 */
export const ScanProgress: React.FC<{ channel: ChannelType }> = ({ channel }) => {
  const [elapsed, setElapsed] = useState(0);
  const stages = stagesFor(channel);
  const ChannelIcon = channelMeta(channel).icon;

  useEffect(() => {
    const started = performance.now();
    const t = setInterval(() => setElapsed((performance.now() - started) / 1000), 100);
    return () => clearInterval(t);
  }, []);

  return (
    <motion.div initial={{ opacity: 0, scale: 0.98 }} animate={{ opacity: 1, scale: 1 }} className="panel relative overflow-hidden" role="status" aria-live="polite">
      <div className="grid gap-0 md:grid-cols-[280px_1fr]">
        {/* Radar */}
        <div className="relative flex flex-col items-center justify-center gap-5 border-b border-line bg-ink-950/40 p-8 md:border-b-0 md:border-r">
          <div className="relative size-40">
            {[0, 1, 2].map((i) => (
              <span key={i} className="absolute rounded-full border border-sky-400/20" style={{ inset: `${i * 18}%` }} />
            ))}
            <motion.div
              className="absolute inset-0 rounded-full"
              style={{ background: 'conic-gradient(from 0deg, transparent 0deg, rgb(56 189 248 / 0.35) 50deg, transparent 60deg)' }}
              animate={{ rotate: 360 }}
              transition={{ duration: 2.4, repeat: Infinity, ease: 'linear' }}
            />
            <span className="absolute inset-0 m-auto flex size-12 items-center justify-center rounded-2xl border border-sky-400/40 bg-ink-850 text-sky-300 shadow-[0_0_30px_-4px_rgb(56_189_248/0.6)]">
              <ChannelIcon className="size-5" />
            </span>
          </div>
          <div className="text-center">
            <p className="text-sm font-medium text-white">Analyzing {channelMeta(channel).label.toLowerCase()} payload</p>
            <p className="mt-1 font-mono text-xs tabular-nums text-slate-500">{elapsed.toFixed(1)}s elapsed</p>
          </div>
        </div>

        {/* Pipeline */}
        <div className="p-6 sm:p-8">
          <p className="eyebrow mb-1">Server-side analysis pipeline</p>
          <p className="mb-5 text-[13px] text-slate-400">These run together in a single request. Results appear as soon as the server responds.</p>
          <motion.ol variants={stagger} initial="hidden" animate="show" className="space-y-2.5">
            {stages.map((s, i) => (
              <motion.li key={s.label} variants={fadeUp} className="relative flex items-center gap-3.5 overflow-hidden rounded-xl border border-line bg-white/[0.02] px-3.5 py-3">
                <motion.span
                  aria-hidden
                  className="absolute inset-y-0 left-0 w-1/3 bg-gradient-to-r from-transparent via-sky-400/[0.08] to-transparent"
                  animate={{ x: ['-100%', '400%'] }}
                  transition={{ duration: 2.2, repeat: Infinity, ease: 'easeInOut', delay: i * 0.25 }}
                />
                <span className="relative flex size-8 shrink-0 items-center justify-center rounded-lg border border-sky-400/25 bg-sky-400/10 text-sky-300">
                  <s.icon className="size-4" />
                </span>
                <span className="relative min-w-0 flex-1">
                  <span className="block text-[13.5px] font-medium text-slate-100">{s.label}</span>
                  <span className="block truncate text-xs text-slate-500">{s.detail}</span>
                </span>
                <span className="relative flex gap-1" aria-hidden>
                  {[0, 1, 2].map((d) => (
                    <motion.span key={d} className="size-1 rounded-full bg-sky-300" animate={{ opacity: [0.2, 1, 0.2] }} transition={{ duration: 1.2, repeat: Infinity, delay: d * 0.2 + i * 0.1 }} />
                  ))}
                </span>
              </motion.li>
            ))}
          </motion.ol>
        </div>
      </div>
    </motion.div>
  );
};
