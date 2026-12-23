import React from 'react';
import { motion } from 'framer-motion';
import { AlertTriangle, CheckCircle2, ExternalLink, Link2Off } from 'lucide-react';
import type { LinkThreat } from '../types/scan';
import { cn } from '../lib/ui';
import { fadeUp, stagger } from '../lib/motion';
import { EmptyState } from './ui/States';

const ENTROPY_HIGH = 3.8;

const Metric: React.FC<{ label: string; value: React.ReactNode; note?: React.ReactNode; bad?: boolean }> = ({ label, value, note, bad }) => (
  <div className={cn('rounded-xl border p-3', bad ? 'border-rose-500/25 bg-rose-500/[0.06]' : 'border-line bg-white/[0.02]')}>
    <p className="text-[11px] text-slate-500">{label}</p>
    <p className={cn('mt-0.5 font-mono text-[13px] font-medium', bad ? 'text-rose-200' : 'text-slate-100')}>{value}</p>
    {note && <p className="mt-0.5 text-[11px] text-slate-500">{note}</p>}
  </div>
);

export const LinkThreatView: React.FC<{ links: LinkThreat[] }> = ({ links }) => {
  if (!links?.length) return <EmptyState icon={Link2Off} title="No links found" description="No hyperlinks were extracted from this payload." />;

  return (
    <motion.ul variants={stagger} initial="hidden" animate="show" className="space-y-4">
      {links.map((link, idx) => {
        const highEntropy = link.entropy > ENTROPY_HIGH && !link.is_official;
        const usesHttps = link.url.toLowerCase().startsWith('https:');
        const isUpi = link.url.toLowerCase().startsWith('upi:');
        const young = link.domain_age_days != null && link.domain_age_days < 30;
        const risky = highEntropy || link.suspicious_tld || link.mismatch || young;
        return (
          <motion.li key={`${link.url}-${idx}`} variants={fadeUp} className="rounded-2xl border border-line bg-ink-950/40 p-4 sm:p-5">
            <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
              <div className="min-w-0 space-y-1">
                <p className="flex items-center gap-2 font-mono text-[13px] text-slate-100">
                  <ExternalLink className="size-3.5 shrink-0 text-slate-500" />
                  <span className="truncate" title={link.url}>{link.url}</span>
                </p>
                {link.display_text && link.display_text !== link.url && (
                  <p className="truncate pl-5.5 text-xs text-slate-500">Shown as: <span className="text-slate-300">{link.display_text}</span></p>
                )}
              </div>
              <span className={cn('inline-flex max-w-full items-start gap-1.5 self-start rounded-lg border px-2.5 py-1 text-xs leading-snug sm:max-w-[45%]', risky ? 'border-rose-500/30 bg-rose-500/10 text-rose-200' : 'border-emerald-500/30 bg-emerald-500/10 text-emerald-200')}>
                {risky ? <AlertTriangle className="mt-px size-3.5 shrink-0" /> : <CheckCircle2 className="mt-px size-3.5 shrink-0" />}
                {link.risk_contribution || (risky ? 'Risk signal' : 'Clean signal')}
              </span>
            </div>

            <div className="mt-4 grid grid-cols-2 gap-2.5 lg:grid-cols-4">
              <Metric
                label="Shannon entropy"
                value={Number.isFinite(link.entropy) ? link.entropy.toFixed(2) : 'N/A'}
                bad={highEntropy}
                note={
                  <span className="mt-1 block h-1 overflow-hidden rounded-full bg-white/5">
                    <motion.span className={cn('block h-full rounded-full', highEntropy ? 'bg-rose-400' : 'bg-sky-400')} initial={{ width: 0 }} animate={{ width: `${Math.min(100, (link.entropy / 5) * 100)}%` }} transition={{ duration: 0.8, delay: 0.2 }} />
                  </span>
                }
              />
              <Metric
                label="Domain age"
                value={link.domain_age_days != null ? `${link.domain_age_days.toLocaleString()} days` : 'Unknown'}
                bad={young}
                note={link.domain_age_days == null ? 'No registration record found' : 'From the public domain registry'}
              />
              <Metric label="Top-level domain" value={link.suspicious_tld ? 'High-risk TLD' : 'Standard'} bad={link.suspicious_tld} note={link.domain} />
              <Metric label="Brand / text match" value={link.mismatch ? 'Mismatch' : 'Aligned'} bad={link.mismatch} note={link.impersonated_brand ? `Impersonates ${link.impersonated_brand}` : undefined} />
              <Metric label="Link shortener" value={link.is_shortener ? 'Yes' : 'No'} bad={link.is_shortener} />
              {!isUpi && <Metric label="Connection" value={usesHttps ? 'HTTPS (encrypted)' : 'HTTP (not encrypted)'} bad={!usesHttps} note={usesHttps ? 'Scam sites use HTTPS too' : undefined} />}
              {link.is_official && <Metric label="Website owner" value="Known official site" />}
              {link.excessive_subdomains !== undefined && <Metric label="Subdomains" value={link.excessive_subdomains ? 'Excessive' : 'Normal'} bad={link.excessive_subdomains} />}
            </div>
          </motion.li>
        );
      })}
    </motion.ul>
  );
};
