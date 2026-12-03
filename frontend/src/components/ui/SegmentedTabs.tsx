import React, { useId } from 'react';
import { motion } from 'framer-motion';
import type { LucideIcon } from 'lucide-react';
import { cn } from '../../lib/ui';

export interface SegmentOption<T extends string> {
  value: T;
  label: React.ReactNode;
  icon?: LucideIcon;
  count?: number;
}

interface SegmentedTabsProps<T extends string> {
  value: T;
  onChange: (value: T) => void;
  options: SegmentOption<T>[];
  size?: 'sm' | 'md';
  className?: string;
  ariaLabel?: string;
}

/** Pill-style tab group; the active highlight slides between options. */
export function SegmentedTabs<T extends string>({ value, onChange, options, size = 'md', className, ariaLabel }: SegmentedTabsProps<T>) {
  const layoutId = useId();
  return (
    <div role="tablist" aria-label={ariaLabel} className={cn('inline-flex max-w-full items-center gap-0.5 overflow-x-auto rounded-xl border border-line bg-ink-950/60 p-1', className)}>
      {options.map((opt) => {
        const active = opt.value === value;
        const Icon = opt.icon;
        return (
          <button
            key={opt.value}
            role="tab"
            type="button"
            aria-selected={active}
            onClick={() => onChange(opt.value)}
            className={cn(
              'relative isolate inline-flex shrink-0 items-center gap-1.5 rounded-lg font-medium whitespace-nowrap transition-colors duration-200',
              size === 'sm' ? 'h-7 px-2.5 text-xs' : 'h-9 px-3.5 text-[13px]',
              active ? 'text-white' : 'text-slate-400 hover:text-slate-200',
            )}
          >
            {active && (
              <motion.span
                layoutId={layoutId}
                transition={{ type: 'spring', stiffness: 420, damping: 34 }}
                className="absolute inset-0 -z-10 rounded-lg border border-sky-400/30 bg-sky-400/[0.12] shadow-[0_0_20px_-6px_rgb(56_189_248/0.6)]"
              />
            )}
            {Icon && <Icon className={cn('size-3.5', active && 'text-sky-300')} />}
            {opt.label}
            {opt.count !== undefined && (
              <span className={cn('rounded-full px-1.5 font-mono text-[10px]', active ? 'bg-sky-400/20 text-sky-200' : 'bg-white/5 text-slate-500')}>
                {opt.count}
              </span>
            )}
          </button>
        );
      })}
    </div>
  );
}
