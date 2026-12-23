import React, { useState } from 'react';
import { AnimatePresence, motion } from 'framer-motion';
import {
  AlertOctagon, AlertTriangle, ClipboardList, Cpu, Globe, Info, LayoutList, Mail, QrCode, ShieldAlert, ShieldCheck,
  TrendingDown, TrendingUp, Tags, type LucideIcon,
} from 'lucide-react';
import type { ScanResponse } from '../types/scan';
import { cn, formatDateTime, tierStyle } from '../lib/ui';
import { fadeUp, panelSwap, stagger } from '../lib/motion';
import { HeaderAnalysisView } from './HeaderAnalysisView';
import { LinkThreatView } from './LinkThreatView';
import { ExportButton } from './ExportButton';
import { RiskGauge, SeverityScale } from './results/RiskGauge';
import { explainFactor } from './results/explain';
import { ScanAssistantPanel } from './results/ScanAssistantPanel';
import { ChannelBadge, RiskBadge, Tag } from './ui/Badges';
import { SegmentedTabs } from './ui/SegmentedTabs';
import { AlertSlot, EmptyState } from './ui/States';

type Tab = 'overview' | 'links' | 'headers';

const tierIcon: Record<string, LucideIcon> = { Critical: AlertOctagon, High: ShieldAlert, Medium: AlertTriangle, Low: ShieldCheck };
const keywordTone = { high: 'Critical', medium: 'Medium', low: 'Low' } as const;

const Section: React.FC<{ title: string; icon: LucideIcon; children: React.ReactNode; aside?: React.ReactNode; className?: string }> = ({ title, icon: Icon, children, aside, className }) => (
  <motion.section variants={fadeUp} className={cn('panel p-5 sm:p-6', className)}>
    <header className="mb-4 flex flex-wrap items-center justify-between gap-2">
      <h2 className="flex items-center gap-2 text-[15px] font-semibold"><Icon className="size-4 text-sky-300" />{title}</h2>
      {aside}
    </header>
    {children}
  </motion.section>
);

export const StagedVerdictReveal: React.FC<{ scan: ScanResponse }> = ({ scan }) => {
  const [tab, setTab] = useState<Tab>('overview');
  const [actionError, setActionError] = useState<string | null>(null);
  const t = tierStyle(scan.risk_tier);
  const TierIcon = tierIcon[t.label] ?? ShieldCheck;
  const links = scan.link_analysis ?? [];
  const factors = (scan.shap_explanations ?? []).map(explainFactor);
  const maxWeight = Math.max(40, ...factors.map((f) => f.weight));
  const keywords = scan.suspicious_keywords ?? [];
  const recommendations = scan.security_recommendations ?? [];

  const tabs = [
    { value: 'overview' as const, label: 'Overview', icon: LayoutList },
    ...(links.length ? [{ value: 'links' as const, label: 'Links', icon: Globe, count: links.length }] : []),
    ...(scan.header_analysis ? [{ value: 'headers' as const, label: 'Email headers', icon: Mail }] : []),
  ];

  return (
    <motion.div variants={stagger} initial="hidden" animate="show" className="space-y-6">
      {/* Verdict hero */}
      <motion.section variants={fadeUp} className="panel relative overflow-hidden">
        <div aria-hidden className="pointer-events-none absolute -left-28 -top-28 size-96" style={{ background: `radial-gradient(closest-side, ${t.color}, transparent)`, opacity: 0.12 }} />
        <div className="relative flex flex-col items-center gap-6 p-6 sm:p-8 md:flex-row md:items-center">
          <RiskGauge score={scan.risk_score} tier={scan.risk_tier} />
          <div className="w-full min-w-0 flex-1 space-y-4 text-center md:text-left">
            <div className="flex flex-wrap items-center justify-center gap-2 md:justify-start">
              <span className={cn('inline-flex items-center gap-1.5 rounded-full border px-3 py-1 text-sm font-medium', t.bg, t.border, t.text)}>
                <TierIcon className="size-4" /> {t.label} risk
              </span>
              <ChannelBadge channel={scan.channel} />
              <Tag>{scan.detected_language}</Tag>
            </div>
            <div>
              <p className="eyebrow">Detected threat category</p>
              <h1 className="mt-1 text-2xl font-semibold sm:text-3xl">{scan.detected_category}</h1>
              <p className="mt-1.5 font-mono text-xs text-slate-500">{scan.id} · {formatDateTime(scan.created_at)}</p>
            </div>
            <div className="max-w-md md:max-w-sm"><SeverityScale tier={scan.risk_tier} /></div>
          </div>
        </div>
        <div className="relative flex flex-col gap-3 border-t border-line bg-ink-950/30 px-5 py-4 sm:px-8 xl:flex-row xl:items-center xl:justify-between">
          <SegmentedTabs value={tab} onChange={setTab} options={tabs} ariaLabel="Result sections" />
          <ExportButton scanId={scan.id} onError={setActionError} />
        </div>
      </motion.section>

      <AlertSlot tone="error" message={actionError} onDismiss={() => setActionError(null)} />

      <AnimatePresence mode="wait">
        <motion.div key={tab} {...panelSwap}>
          {tab === 'links' && (
            <Section title="Link forensics" icon={Globe} aside={<span className="font-mono text-[11px] text-slate-500">Entropy · RDAP · TLD · brand</span>}>
              <LinkThreatView links={links} />
            </Section>
          )}

          {tab === 'headers' && scan.header_analysis && (
            <Section title="Email header analysis" icon={Mail} aside={<span className="font-mono text-[11px] text-slate-500">SPF · DMARC · Return-Path</span>}>
              <HeaderAnalysisView analysis={scan.header_analysis} />
            </Section>
          )}

          {tab === 'overview' && (
            <motion.div variants={stagger} initial="hidden" animate="show" className="grid gap-6 lg:grid-cols-3">
              <div className="space-y-6 lg:col-span-2">
                {scan.decoded_qr_url && (
                  <motion.div variants={fadeUp} className="panel flex items-start gap-3 border-violet-400/25 p-4">
                    <QrCode className="mt-0.5 size-5 shrink-0 text-violet-300" />
                    <div className="min-w-0">
                      <p className="text-[13px] font-medium text-slate-200">Decoded QR destination</p>
                      <p className="mt-0.5 break-all font-mono text-[13px] text-violet-200">{scan.decoded_qr_url}</p>
                    </div>
                  </motion.div>
                )}

                <Section
                  title="Why this score"
                  icon={Cpu}
                  aside={
                    <span className="flex items-center gap-3 text-[11px] text-slate-500">
                      <span className="flex items-center gap-1"><span className="size-2 rounded-full bg-rose-400" />Raises risk</span>
                      <span className="flex items-center gap-1"><span className="size-2 rounded-full bg-emerald-400" />Lowers risk</span>
                    </span>
                  }
                >
                  {factors.length ? (
                    <motion.ul variants={stagger} className="space-y-3">
                      {factors.map((f, i) => (
                        <motion.li key={i} variants={fadeUp} className="group rounded-xl border border-line bg-white/[0.02] p-4 transition-colors hover:border-line-strong hover:bg-white/[0.035]">
                          <div className="flex items-start justify-between gap-3">
                            <p className="flex items-start gap-2 text-[14px] font-medium text-slate-100">
                              {f.increasesRisk ? <TrendingUp className="mt-0.5 size-4 shrink-0 text-rose-300" /> : <TrendingDown className="mt-0.5 size-4 shrink-0 text-emerald-300" />}
                              {f.title}
                            </p>
                            <span className={cn('shrink-0 font-mono text-xs font-semibold', f.increasesRisk ? 'text-rose-300' : 'text-emerald-300')}>
                              {f.weight === 0 ? '0' : `${f.increasesRisk ? '+' : '−'}${f.weight.toFixed(1)}`}
                            </span>
                          </div>
                          <div className="mt-2.5 h-1.5 overflow-hidden rounded-full bg-white/5">
                            <motion.div
                              className={cn('h-full rounded-full', f.increasesRisk ? 'bg-gradient-to-r from-rose-500 to-orange-400' : 'bg-gradient-to-r from-emerald-500 to-teal-300')}
                              initial={{ width: 0 }}
                              animate={{ width: `${(f.weight / maxWeight) * 100}%` }}
                              transition={{ duration: 0.9, delay: 0.3 + i * 0.08, ease: [0.16, 1, 0.3, 1] }}
                            />
                          </div>
                          {f.description && <p className="mt-2.5 text-[13px] leading-relaxed text-slate-400">{f.description}</p>}
                        </motion.li>
                      ))}
                    </motion.ul>
                  ) : (
                    <EmptyState icon={ShieldCheck} title="No anomalous signals" description="The model found nothing that raised the risk of this message." className="py-8" />
                  )}
                </Section>

                {keywords.length > 0 && (
                  <Section title="Suspicious keywords" icon={Tags} aside={<span className="font-mono text-[11px] text-slate-500">{keywords.length} found</span>}>
                    <ul className="flex flex-wrap gap-2">
                      {keywords.map((k, i) => {
                        const kt = tierStyle(keywordTone[k.risk_level] ?? 'Low');
                        return (
                          <motion.li
                            key={`${k.keyword}-${i}`}
                            initial={{ opacity: 0, scale: 0.9 }}
                            animate={{ opacity: 1, scale: 1 }}
                            transition={{ delay: 0.2 + i * 0.04 }}
                            title={k.description}
                            className={cn('group relative rounded-lg border px-2.5 py-1.5', kt.border, kt.bg)}
                          >
                            <span className={cn('font-mono text-[13px]', kt.text)}>"{k.keyword}"</span>
                            <span className="ml-2 text-[11px] text-slate-400">{k.category}</span>
                          </motion.li>
                        );
                      })}
                    </ul>
                  </Section>
                )}
              </div>

              <div className="space-y-6">
                <Section title="Recommended actions" icon={ClipboardList}>
                  {recommendations.length ? (
                    <ol className="space-y-2.5">
                      {recommendations.map((rec, i) => (
                        <motion.li key={i} variants={fadeUp} className="flex gap-3 text-[13px] leading-relaxed text-slate-300">
                          <span className="flex size-6 shrink-0 items-center justify-center rounded-lg border border-sky-400/30 bg-sky-400/10 font-mono text-[11px] text-sky-200">{i + 1}</span>
                          {rec}
                        </motion.li>
                      ))}
                    </ol>
                  ) : (
                    <p className="text-[13px] text-slate-500">No specific actions were returned for this scan.</p>
                  )}
                </Section>

                <Section title="Scan information" icon={Info}>
                  <dl className="space-y-2.5 text-[13px]">
                    {[
                      ['Verdict', <RiskBadge key="b" tier={scan.risk_tier} score={scan.risk_score} />],
                      ['Channel', <ChannelBadge key="c" channel={scan.channel} />],
                      ['Language', scan.detected_language],
                      ['Links analyzed', links.length],
                      ['Header analysis', scan.header_analysis ? 'Available' : 'Not applicable'],
                      ['Scanned', formatDateTime(scan.created_at)],
                    ].map(([k, v]) => (
                      <div key={String(k)} className="flex items-center justify-between gap-3">
                        <dt className="text-slate-500">{k}</dt>
                        <dd className="text-right text-slate-200">{v}</dd>
                      </div>
                    ))}
                  </dl>
                  <details className="group mt-4 rounded-xl border border-line bg-ink-950/40">
                    <summary className="cursor-pointer select-none px-3 py-2 text-xs text-slate-400 transition hover:text-white">Submitted content</summary>
                    <pre className="max-h-56 overflow-auto whitespace-pre-wrap break-words border-t border-line px-3 py-2 font-mono text-xs text-slate-300">{scan.raw_input}</pre>
                  </details>
                </Section>
              </div>
            </motion.div>
          )}
        </motion.div>
      </AnimatePresence>

      <ScanAssistantPanel scan={scan} />
    </motion.div>
  );
};
