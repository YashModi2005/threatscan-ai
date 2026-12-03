import React from 'react';
import { motion } from 'framer-motion';
import { AlertTriangle, CheckCircle2, XCircle, type LucideIcon } from 'lucide-react';
import type { HeaderAnalysis } from '../types/scan';
import { cn, tierStyle } from '../lib/ui';
import { fadeUp, stagger } from '../lib/motion';

type State = 'pass' | 'fail' | 'warn';
const states: Record<State, { icon: LucideIcon; cls: string }> = {
  pass: { icon: CheckCircle2, cls: 'border-emerald-500/30 bg-emerald-500/[0.07] text-emerald-200' },
  fail: { icon: XCircle, cls: 'border-rose-500/30 bg-rose-500/[0.07] text-rose-200' },
  warn: { icon: AlertTriangle, cls: 'border-amber-500/30 bg-amber-500/[0.07] text-amber-200' },
};

const AuthCheck: React.FC<{ label: string; state: State; value: string }> = ({ label, state, value }) => {
  const { icon: Icon, cls } = states[state];
  return (
    <motion.div variants={fadeUp} className={cn('rounded-xl border p-4', cls)}>
      <p className="text-[11px] uppercase tracking-wider opacity-70">{label}</p>
      <p className="mt-1.5 flex items-center gap-2 font-mono text-sm font-semibold"><Icon className="size-4" />{value}</p>
    </motion.div>
  );
};

export const HeaderAnalysisView: React.FC<{ analysis: HeaderAnalysis }> = ({ analysis }) => {
  const spfPass = analysis.spf_status?.toLowerCase().includes('pass');
  const dmarcPass = analysis.dmarc_status?.toLowerCase().includes('pass');
  const mismatches = analysis.mismatches ?? [];

  const rows: [string, string][] = [
    ['From', analysis.from_header || 'N/A'],
    ['Reply-To', analysis.reply_to || 'Aligned with From'],
    ['Return-Path', analysis.return_path || 'N/A'],
    ['Received hops', `${analysis.received_hops} relay hop${analysis.received_hops === 1 ? '' : 's'}`],
  ];

  return (
    <motion.div variants={stagger} initial="hidden" animate="show" className="space-y-5">
      <div className="grid gap-3 sm:grid-cols-3">
        <AuthCheck label="SPF" state={spfPass ? 'pass' : 'fail'} value={analysis.spf_status || 'FAIL / SOFTFAIL'} />
        <AuthCheck label="DMARC" state={dmarcPass ? 'pass' : 'warn'} value={analysis.dmarc_status || 'MISSING / NONE'} />
        <AuthCheck label="Sender alignment" state={mismatches.length ? 'fail' : 'pass'} value={mismatches.length ? `${mismatches.length} mismatch${mismatches.length > 1 ? 'es' : ''}` : 'Aligned'} />
      </div>

      <motion.dl variants={fadeUp} className="divide-y divide-line rounded-xl border border-line bg-ink-950/40">
        {rows.map(([k, v]) => (
          <div key={k} className="flex flex-col gap-1 px-4 py-3 sm:flex-row sm:items-center sm:justify-between sm:gap-6">
            <dt className="text-[13px] text-slate-500">{k}</dt>
            <dd className="min-w-0 break-all font-mono text-[13px] text-slate-100 sm:text-right">{v}</dd>
          </div>
        ))}
      </motion.dl>

      {mismatches.length > 0 && (
        <motion.div variants={fadeUp} className="space-y-2.5">
          <h3 className="text-sm font-semibold">Header mismatches</h3>
          {mismatches.map((m, i) => {
            const t = tierStyle(m.severity);
            return (
              <div key={i} className={cn('rounded-xl border p-4', t.border, t.bg)}>
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <p className="text-[13px] font-medium text-white">{m.field}</p>
                  <span className={cn('font-mono text-[11px] uppercase', t.text)}>{m.severity}</span>
                </div>
                <p className="mt-1 text-[13px] text-slate-300">{m.issue}</p>
                <p className="mt-2 break-all font-mono text-xs text-slate-400">{m.from_val} <span className="text-slate-600">≠</span> {m.target_val}</p>
              </div>
            );
          })}
        </motion.div>
      )}
    </motion.div>
  );
};
