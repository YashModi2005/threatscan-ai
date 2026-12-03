import React from 'react';
import { channelMeta, cn, tierStyle } from '../../lib/ui';

export const RiskBadge: React.FC<{ tier: string; score?: number; className?: string }> = ({ tier, score, className }) => {
  const t = tierStyle(tier);
  return (
    <span className={cn('inline-flex items-center gap-1.5 rounded-full border px-2.5 py-0.5 text-xs font-medium', t.bg, t.border, t.text, className)}>
      <span className={cn('size-1.5 rounded-full', t.dot)} />
      {t.label}
      {score !== undefined && <span className="font-mono text-[11px] opacity-80">{Math.round(score)}</span>}
    </span>
  );
};

export const ChannelIcon: React.FC<{ channel: string; className?: string }> = ({ channel, className }) => {
  const c = channelMeta(channel);
  const Icon = c.icon;
  return (
    <span className={cn('inline-flex size-8 shrink-0 items-center justify-center rounded-lg border border-line bg-white/[0.04]', className)}>
      <Icon className={cn('size-4', c.tint)} />
    </span>
  );
};

export const ChannelBadge: React.FC<{ channel: string; className?: string }> = ({ channel, className }) => {
  const c = channelMeta(channel);
  const Icon = c.icon;
  return (
    <span className={cn('inline-flex items-center gap-1.5 rounded-md border border-line bg-white/[0.04] px-2 py-0.5 text-xs text-slate-200', className)}>
      <Icon className={cn('size-3.5', c.tint)} />
      {c.label}
    </span>
  );
};

export const Tag: React.FC<{ children: React.ReactNode; className?: string }> = ({ children, className }) => (
  <span className={cn('inline-flex items-center gap-1 rounded-md border border-line bg-white/[0.04] px-2 py-0.5 font-mono text-[11px] text-slate-300', className)}>
    {children}
  </span>
);
