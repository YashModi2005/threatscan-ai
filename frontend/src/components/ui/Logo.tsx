import React from 'react';
import { cn } from '../../lib/ui';

/** Shield mark with a scan line; drawn inline so it needs no asset. */
export const LogoMark: React.FC<{ className?: string }> = ({ className }) => (
  <svg viewBox="0 0 32 32" className={cn('size-8', className)} aria-hidden>
    <defs>
      <linearGradient id="ts-logo" x1="0" y1="0" x2="1" y2="1">
        <stop offset="0" stopColor="#7DD3FC" />
        <stop offset="1" stopColor="#2563EB" />
      </linearGradient>
    </defs>
    <path d="M16 2.5 4.5 7v8.2c0 7.1 4.9 12.6 11.5 14.3 6.6-1.7 11.5-7.2 11.5-14.3V7L16 2.5Z" fill="url(#ts-logo)" opacity="0.16" />
    <path d="M16 2.5 4.5 7v8.2c0 7.1 4.9 12.6 11.5 14.3 6.6-1.7 11.5-7.2 11.5-14.3V7L16 2.5Z" fill="none" stroke="url(#ts-logo)" strokeWidth="1.8" strokeLinejoin="round" />
    <path d="M9.5 16h13" stroke="#7DD3FC" strokeWidth="1.8" strokeLinecap="round" />
    <circle cx="16" cy="16" r="2.4" fill="#0B1220" stroke="#7DD3FC" strokeWidth="1.6" />
  </svg>
);

export const Logo: React.FC<{ className?: string; compact?: boolean }> = ({ className, compact }) => (
  <span className={cn('inline-flex items-center gap-2.5', className)}>
    <LogoMark />
    {!compact && (
      <span className="text-[15px] font-semibold tracking-tight text-white">
        ThreatScan<span className="text-sky-300"> AI</span>
      </span>
    )}
  </span>
);
