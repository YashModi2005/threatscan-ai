import React from 'react';
import { motion } from 'framer-motion';
import { cn, RISK_TIERS, tierStyle } from '../../lib/ui';
import { AnimatedNumber } from '../ui/AnimatedNumber';

// 240° arc, open at the bottom
const R = 42;
const C = 2 * Math.PI * R;
const ARC = (240 / 360) * C;

export const RiskGauge: React.FC<{ score: number; tier: string }> = ({ score, tier }) => {
  const t = tierStyle(tier);
  const pct = Math.max(0, Math.min(100, score)) / 100;
  return (
    <div className="relative size-44 shrink-0">
      <div className="absolute inset-0" style={{ background: `radial-gradient(closest-side, ${t.color}, transparent)`, opacity: 0.2 }} />
      <svg viewBox="0 0 100 100" className="relative size-full rotate-[150deg]">
        <circle cx="50" cy="50" r={R} fill="none" stroke="rgba(148,163,184,0.12)" strokeWidth="7" strokeLinecap="round" strokeDasharray={`${ARC} ${C}`} />
        <motion.circle
          cx="50" cy="50" r={R} fill="none" stroke={t.color} strokeWidth="7" strokeLinecap="round"
          strokeDasharray={`${ARC} ${C}`}
          initial={{ strokeDashoffset: ARC }}
          animate={{ strokeDashoffset: ARC * (1 - pct) }}
          transition={{ duration: 1.3, ease: [0.16, 1, 0.3, 1], delay: 0.15 }}
          style={{ filter: `drop-shadow(0 0 6px ${t.color}88)` }}
        />
      </svg>
      <div className="absolute inset-0 flex flex-col items-center justify-center">
        <AnimatedNumber value={Math.round(score)} className="text-5xl font-semibold tracking-tight text-white tabular-nums" />
        <span className="font-mono text-[11px] text-slate-500">risk / 100</span>
      </div>
    </div>
  );
};

/** Four-step severity scale with the scan's tier lit. */
export const SeverityScale: React.FC<{ tier: string }> = ({ tier }) => {
  const active = tierStyle(tier).label;
  const order = [...RISK_TIERS].reverse(); // Low → Critical
  return (
    <div className="w-full space-y-1.5">
      <div className="flex gap-1">
        {order.map((t, i) => {
          const s = tierStyle(t);
          const lit = order.indexOf(active as typeof t) >= i;
          return (
            <motion.span
              key={t}
              className="h-1.5 flex-1 rounded-full"
              initial={{ backgroundColor: 'rgba(148,163,184,0.12)' }}
              animate={{ backgroundColor: lit ? s.color : 'rgba(148,163,184,0.12)' }}
              transition={{ delay: 0.5 + i * 0.12, duration: 0.3 }}
            />
          );
        })}
      </div>
      <div className="flex justify-between font-mono text-[10px] uppercase tracking-wider">
        {order.map((t) => (
          <span key={t} className={cn(t === active ? tierStyle(t).text : 'text-slate-600')}>{t}</span>
        ))}
      </div>
    </div>
  );
};
