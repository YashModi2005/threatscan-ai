import React from 'react';
import { motion } from 'framer-motion';
import type { LucideIcon } from 'lucide-react';
import { cn } from '../../lib/ui';
import { fadeUp } from '../../lib/motion';
import { AnimatedNumber } from './AnimatedNumber';

type Tone = 'sky' | 'rose' | 'amber' | 'emerald' | 'violet' | 'slate' | 'orange';

const tones: Record<Tone, { icon: string; glow: string }> = {
  sky: { icon: 'text-sky-300 bg-sky-400/10 border-sky-400/25', glow: 'from-sky-400/15' },
  rose: { icon: 'text-rose-300 bg-rose-400/10 border-rose-400/25', glow: 'from-rose-400/15' },
  amber: { icon: 'text-amber-300 bg-amber-400/10 border-amber-400/25', glow: 'from-amber-400/15' },
  orange: { icon: 'text-orange-300 bg-orange-400/10 border-orange-400/25', glow: 'from-orange-400/15' },
  emerald: { icon: 'text-emerald-300 bg-emerald-400/10 border-emerald-400/25', glow: 'from-emerald-400/15' },
  violet: { icon: 'text-violet-300 bg-violet-400/10 border-violet-400/25', glow: 'from-violet-400/15' },
  slate: { icon: 'text-slate-300 bg-white/5 border-line-strong', glow: 'from-white/5' },
};

export const IconTile: React.FC<{ icon: LucideIcon; tone?: Tone; className?: string }> = ({ icon: Icon, tone = 'sky', className }) => (
  <span
    className={cn(
      'inline-flex size-10 shrink-0 items-center justify-center rounded-xl border transition-transform duration-300 group-hover:scale-110 group-hover:-rotate-3',
      tones[tone].icon,
      className,
    )}
  >
    <Icon className="size-5" />
  </span>
);

interface StatCardProps {
  label: string;
  value: number | null;
  icon: LucideIcon;
  tone?: Tone;
  decimals?: number;
  suffix?: string;
  hint?: React.ReactNode;
  loading?: boolean;
  onClick?: () => void;
  className?: string;
}

export const StatCard: React.FC<StatCardProps> = ({ label, value, icon, tone = 'sky', decimals, suffix, hint, loading, onClick, className }) => {
  const Comp = onClick ? motion.button : motion.div;
  return (
    <Comp
      variants={fadeUp}
      onClick={onClick}
      className={cn('panel panel-interactive group relative overflow-hidden p-5 text-left', onClick && 'cursor-pointer', className)}
    >
      <div className={cn('pointer-events-none absolute -right-10 -top-10 size-32 rounded-full bg-gradient-to-br to-transparent opacity-0 blur-2xl transition-opacity duration-500 group-hover:opacity-100', tones[tone].glow)} />
      <div className="relative flex items-start justify-between gap-3">
        <span className="text-[13px] font-medium text-slate-400">{label}</span>
        <IconTile icon={icon} tone={tone} className="size-9 [&_svg]:size-[18px]" />
      </div>
      <div className="relative mt-3 text-3xl font-semibold tracking-tight text-white tabular-nums">
        {loading ? <span className="skeleton inline-block h-8 w-20" /> : value === null ? <span className="text-slate-500">—</span> : (
          <AnimatedNumber value={value} decimals={decimals} suffix={suffix} />
        )}
      </div>
      {hint && <div className="relative mt-1.5 text-xs text-slate-500">{hint}</div>}
    </Comp>
  );
};

interface ChartCardProps {
  title: string;
  description?: string;
  icon?: LucideIcon;
  action?: React.ReactNode;
  children: React.ReactNode;
  className?: string;
}

export const ChartCard: React.FC<ChartCardProps> = ({ title, description, icon: Icon, action, children, className }) => (
  <motion.section variants={fadeUp} className={cn('panel flex min-w-0 flex-col p-5 sm:p-6', className)}>
    <header className="mb-5 flex flex-wrap items-start justify-between gap-3">
      <div className="min-w-0">
        <h2 className="flex items-center gap-2 text-[15px] font-semibold">
          {Icon && <Icon className="size-4 text-sky-300" />}
          {title}
        </h2>
        {description && <p className="mt-1 text-[13px] text-slate-400">{description}</p>}
      </div>
      {action}
    </header>
    <div className="min-h-0 flex-1">{children}</div>
  </motion.section>
);
