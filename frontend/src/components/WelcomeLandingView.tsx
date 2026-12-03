import React, { useEffect, useState } from 'react';
import { motion } from 'framer-motion';
import {
  ArrowRight, Binary, Bot, BrainCircuit, CalendarClock, Puzzle, Cpu, FileDown, FingerprintPattern, Globe,
  Languages, Link2, Lock, ScanSearch, ServerCog, ShieldCheck, Sparkles,
} from 'lucide-react';
import { api } from '../services/api';
import type { BenchmarkMetrics } from '../types/scan';
import { CHANNELS, cn } from '../lib/ui';
import { fadeUp, stagger } from '../lib/motion';
import { Button } from './ui/Button';
import { Logo } from './ui/Logo';
import { AnimatedNumber } from './ui/AnimatedNumber';
import type { AuthTab } from './AuthModal';

interface WelcomeLandingViewProps {
  onOpenAuth: (tab: AuthTab) => void;
}

const reveal = { initial: 'hidden', whileInView: 'show', viewport: { once: true, margin: '-80px' }, variants: stagger } as const;

const channelCopy = [
  { id: 'email' as const, title: 'Email phishing', body: 'Parses raw MIME headers, checks SPF and DMARC, and flags sender, Reply-To and Return-Path mismatches.', tag: 'Header forensics' },
  { id: 'sms' as const, title: 'SMS smishing', body: 'Multilingual intent detection across English, Hindi, Gujarati and Hinglish for KYC, bill and OTP lures.', tag: 'Multilingual NLP' },
  { id: 'whatsapp' as const, title: 'WhatsApp scams', body: 'Weighs forward-chain and APK-attachment signals alongside task-reward, lottery and investment patterns.', tag: 'Social engineering' },
  { id: 'qr' as const, title: 'QR quishing', body: 'Decodes uploaded QR images with OpenCV and PyZbar, then runs the hidden URL through full link forensics.', tag: 'Computer vision' },
];

const pipeline = [
  { icon: Link2, title: 'URL extraction', body: 'Every link and display-text pair is pulled from the payload.' },
  { icon: Binary, title: 'Shannon entropy', body: 'Randomness in domains exposes machine-generated infrastructure.' },
  { icon: CalendarClock, title: 'RDAP domain age', body: 'Live ICANN RDAP lookups catch domains registered days ago.' },
  { icon: BrainCircuit, title: 'ML classification', body: 'An XGBoost model fuses URL features with text intent.' },
  { icon: FingerprintPattern, title: 'Risk attribution', body: 'SHAP weights explain which clue moved the score, and by how much.' },
];

const tech = [
  { icon: ServerCog, title: 'FastAPI backend', body: 'Async scan pipeline with JWT-secured endpoints.' },
  { icon: Cpu, title: 'XGBoost + SHAP', body: 'Gradient-boosted detection with per-feature explanations.' },
  { icon: Bot, title: 'Local Ollama LLM', body: 'Copilot answers run on your machine, not a third-party cloud.' },
  { icon: Languages, title: 'Indic language support', body: 'Hindi, Gujarati and Hinglish scam phrasing understood.' },
  { icon: FileDown, title: 'PDF & JSON evidence', body: 'Export any verdict as an audit-ready report.' },
  { icon: Puzzle, title: 'Browser extension', body: 'Scan suspicious mail without leaving your inbox.' },
];

/** Illustrative product preview — clearly labelled as an example, not live data. */
const HeroPreview: React.FC = () => (
  <motion.div
    initial={{ opacity: 0, y: 24, rotateX: 8 }}
    animate={{ opacity: 1, y: 0, rotateX: 0 }}
    transition={{ duration: 0.9, ease: [0.16, 1, 0.3, 1], delay: 0.25 }}
    className="relative mx-auto w-full max-w-md [perspective:1200px]"
  >
    <div className="absolute -inset-10 bg-[radial-gradient(closest-side,rgb(56_189_248/0.16),transparent)]" />
    <div className="panel relative overflow-hidden p-5">
      <div className="mb-4 flex items-center justify-between">
        <span className="eyebrow">Example verdict</span>
        <span className="rounded-md border border-line bg-white/[0.04] px-2 py-0.5 font-mono text-[10px] text-slate-400">SMS</span>
      </div>

      <div className="relative overflow-hidden rounded-xl border border-line bg-ink-950/70 p-4 font-mono text-[12.5px] leading-relaxed text-slate-300">
        Dear customer, your account is{' '}
        <mark className="rounded bg-rose-500/20 px-0.5 text-rose-200">suspended</mark>. Update KYC{' '}
        <mark className="rounded bg-amber-500/20 px-0.5 text-amber-200">within 24 hours</mark> at{' '}
        <mark className="rounded bg-rose-500/20 px-0.5 text-rose-200">sbi-kyc-verify.top</mark>
        <span className="pointer-events-none absolute inset-x-0 top-0 h-full bg-gradient-to-b from-transparent via-sky-400/15 to-transparent animate-scan-line" />
      </div>

      <div className="mt-4 flex items-center gap-4">
        <div className="relative size-20 shrink-0">
          <svg viewBox="0 0 36 36" className="size-full -rotate-90">
            <circle cx="18" cy="18" r="15.9" fill="none" stroke="rgba(148,163,184,0.12)" strokeWidth="3" />
            <motion.circle
              cx="18" cy="18" r="15.9" fill="none" stroke="#F43F5E" strokeWidth="3" strokeLinecap="round"
              strokeDasharray="100" initial={{ strokeDashoffset: 100 }} animate={{ strokeDashoffset: 100 - 89 }}
              transition={{ duration: 1.4, delay: 0.9, ease: [0.16, 1, 0.3, 1] }} pathLength={100}
            />
          </svg>
          <span className="absolute inset-0 flex items-center justify-center text-xl font-semibold text-white">89</span>
        </div>
        <div className="min-w-0 space-y-1.5">
          <p className="text-sm font-semibold text-white">OTP / KYC theft attempt</p>
          <span className="inline-flex items-center gap-1.5 rounded-full border border-rose-500/30 bg-rose-500/10 px-2 py-0.5 text-xs text-rose-300">
            <span className="size-1.5 rounded-full bg-rose-400" /> Critical
          </span>
        </div>
      </div>

      <ul className="mt-4 space-y-2">
        {[
          { label: 'Domain registered 4 days ago', w: 88 },
          { label: 'Urgency + link combination', w: 64 },
          { label: 'High-risk .top extension', w: 41 },
        ].map((f, i) => (
          <li key={f.label} className="space-y-1">
            <div className="flex justify-between text-[11.5px] text-slate-400"><span>{f.label}</span><span className="font-mono text-rose-300">+risk</span></div>
            <div className="h-1.5 overflow-hidden rounded-full bg-white/5">
              <motion.div className="h-full rounded-full bg-gradient-to-r from-rose-500 to-orange-400" initial={{ width: 0 }} animate={{ width: `${f.w}%` }} transition={{ duration: 0.9, delay: 1.1 + i * 0.15 }} />
            </div>
          </li>
        ))}
      </ul>
    </div>
  </motion.div>
);

export const WelcomeLandingView: React.FC<WelcomeLandingViewProps> = ({ onOpenAuth }) => {
  const signIn = () => onOpenAuth('signin');
  const getStarted = () => onOpenAuth('register');
  const [metrics, setMetrics] = useState<BenchmarkMetrics | null>(null);

  // The benchmark endpoint is public; hide the section if it can't be reached
  useEffect(() => {
    api.getBenchmarkMetrics().then(setMetrics).catch(() => setMetrics(null));
  }, []);

  return (
    <div className="relative min-h-screen overflow-x-hidden bg-ink-950 text-slate-200">
      {/* Ambient background */}
      <div aria-hidden className="pointer-events-none absolute inset-0 -z-0 overflow-hidden">
        <div className="grid-backdrop absolute inset-0 [mask-image:radial-gradient(ellipse_at_top,black_20%,transparent_65%)]" />
        <div className="absolute -top-64 left-1/2 size-[56rem] -translate-x-1/2 bg-[radial-gradient(closest-side,rgb(14_165_233/0.14),transparent)]" />
        <div className="absolute top-[36rem] -right-56 size-[40rem] bg-[radial-gradient(closest-side,rgb(29_78_216/0.12),transparent)]" />
      </div>

      {/* Nav */}
      <header className="sticky top-0 z-40 border-b border-line/60 bg-ink-950/95">
        <div className="mx-auto flex h-16 max-w-7xl items-center justify-between px-4 sm:px-6 lg:px-8">
          <Logo />
          <nav className="hidden items-center gap-7 text-[13px] text-slate-400 md:flex" aria-label="Landing">
            <a href="#channels" className="transition hover:text-white">Channels</a>
            <a href="#pipeline" className="transition hover:text-white">How it works</a>
            <a href="#explainable" className="transition hover:text-white">Explainable AI</a>
            <a href="#technology" className="transition hover:text-white">Technology</a>
          </nav>
          <div className="flex items-center gap-2">
            <Button variant="ghost" size="sm" onClick={signIn} className="hidden sm:inline-flex">Sign in</Button>
            <Button size="sm" iconRight={ArrowRight} onClick={getStarted}>Get started</Button>
          </div>
        </div>
      </header>

      <main className="relative">
        {/* Hero */}
        <section className="mx-auto grid max-w-7xl items-center gap-14 px-4 pb-20 pt-16 sm:px-6 md:pt-24 lg:grid-cols-[1.1fr_1fr] lg:px-8">
          <motion.div variants={stagger} initial="hidden" animate="show" className="space-y-7 text-center lg:text-left">
            <motion.p variants={fadeUp} className="inline-flex items-center gap-2 rounded-full border border-sky-400/25 bg-sky-400/[0.08] px-3 py-1 text-xs text-sky-200">
              <Sparkles className="size-3.5" /> Explainable, multi-channel threat detection
            </motion.p>
            <motion.h1 variants={fadeUp} className="text-4xl font-semibold leading-[1.08] sm:text-5xl lg:text-6xl">
              Catch the scam<br className="hidden sm:block" /> <span className="bg-gradient-to-r from-sky-300 via-cyan-200 to-blue-400 bg-clip-text text-transparent">before the click.</span>
            </motion.h1>
            <motion.p variants={fadeUp} className="mx-auto max-w-xl text-base leading-relaxed text-slate-400 sm:text-lg lg:mx-0">
              ThreatScan AI inspects suspicious emails, SMS, WhatsApp forwards and QR codes — then shows you exactly
              which clues made it dangerous, from day-old domains to spoofed senders.
            </motion.p>
            <motion.div variants={fadeUp} className="flex flex-col items-center gap-3 sm:flex-row sm:justify-center lg:justify-start">
              <Button size="lg" iconRight={ArrowRight} onClick={getStarted} className="w-full sm:w-auto">Start scanning free</Button>
              <a href="#pipeline" className="inline-flex h-12 items-center gap-2 rounded-xl px-5 text-[15px] font-medium text-slate-300 transition hover:bg-white/5 hover:text-white">
                See how it works
              </a>
            </motion.div>
            <motion.ul variants={fadeUp} className="flex flex-wrap justify-center gap-x-6 gap-y-2 text-[13px] text-slate-500 lg:justify-start">
              <li className="flex items-center gap-1.5"><ShieldCheck className="size-4 text-emerald-400" /> Four channels, one engine</li>
              <li className="flex items-center gap-1.5"><Lock className="size-4 text-sky-300" /> Local AI assistant</li>
              <li className="flex items-center gap-1.5"><Globe className="size-4 text-violet-300" /> Live RDAP lookups</li>
            </motion.ul>
          </motion.div>
          <HeroPreview />
        </section>

        {/* Channels */}
        <section id="channels" className="mx-auto max-w-7xl scroll-mt-20 px-4 py-20 sm:px-6 lg:px-8">
          <motion.div {...reveal} className="space-y-10">
            <motion.div variants={fadeUp} className="max-w-2xl space-y-3">
              <p className="eyebrow">Multi-channel scanning</p>
              <h2 className="text-3xl font-semibold sm:text-4xl">Wherever the lure arrives</h2>
              <p className="text-slate-400">Attackers don't stick to one inbox. Each channel gets analysis tuned to how scams actually look there.</p>
            </motion.div>
            <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
              {channelCopy.map((c) => {
                const Icon = CHANNELS[c.id].icon;
                return (
                  <motion.article key={c.id} variants={fadeUp} className="panel panel-interactive group relative overflow-hidden p-6">
                    <div className="absolute inset-x-0 top-0 h-px bg-gradient-to-r from-transparent via-sky-400/50 to-transparent opacity-0 transition-opacity duration-500 group-hover:opacity-100" />
                    <span className="flex size-11 items-center justify-center rounded-xl border border-line bg-white/[0.04] transition-transform duration-300 group-hover:-translate-y-0.5 group-hover:scale-110">
                      <Icon className={cn('size-5', CHANNELS[c.id].tint)} />
                    </span>
                    <h3 className="mt-5 text-base font-semibold">{c.title}</h3>
                    <p className="mt-2 text-sm leading-relaxed text-slate-400">{c.body}</p>
                    <p className="mt-5 font-mono text-[11px] uppercase tracking-wider text-slate-500">{c.tag}</p>
                  </motion.article>
                );
              })}
            </div>
          </motion.div>
        </section>

        {/* Pipeline */}
        <section id="pipeline" className="scroll-mt-20 border-y border-line/60 bg-ink-900/40 py-20">
          <motion.div {...reveal} className="mx-auto max-w-7xl space-y-12 px-4 sm:px-6 lg:px-8">
            <motion.div variants={fadeUp} className="mx-auto max-w-2xl space-y-3 text-center">
              <p className="eyebrow">AI-powered detection</p>
              <h2 className="text-3xl font-semibold sm:text-4xl">Five stages, under one request</h2>
              <p className="text-slate-400">Intrinsic signals catch brand-new attack infrastructure that static blocklists haven't seen yet.</p>
            </motion.div>
            <ol className="relative grid gap-4 md:grid-cols-5">
              <div aria-hidden className="absolute left-0 right-0 top-[26px] hidden h-px bg-gradient-to-r from-transparent via-sky-400/40 to-transparent md:block" />
              {pipeline.map((s, i) => (
                <motion.li key={s.title} variants={fadeUp} className="relative flex gap-4 md:flex-col md:items-center md:text-center">
                  <span className="relative z-10 flex size-[52px] shrink-0 items-center justify-center rounded-2xl border border-sky-400/30 bg-ink-850 text-sky-300 shadow-[0_0_24px_-6px_rgb(56_189_248/0.5)]">
                    <s.icon className="size-5" />
                  </span>
                  <div className="space-y-1 md:mt-4">
                    <p className="font-mono text-[11px] text-slate-500">0{i + 1}</p>
                    <h3 className="text-[15px] font-semibold">{s.title}</h3>
                    <p className="text-[13px] leading-relaxed text-slate-400">{s.body}</p>
                  </div>
                </motion.li>
              ))}
            </ol>

            {metrics && (
              <motion.div variants={fadeUp} className="panel mx-auto grid max-w-4xl gap-6 p-6 sm:grid-cols-3 sm:p-8">
                <div>
                  <p className="text-3xl font-semibold text-emerald-300"><AnimatedNumber value={metrics.zero_day_ml_accuracy} decimals={1} suffix="%" /></p>
                  <p className="mt-1 text-[13px] text-slate-400">ML accuracy on zero-day domains</p>
                </div>
                <div>
                  <p className="text-3xl font-semibold text-slate-300"><AnimatedNumber value={metrics.blocklist_baseline_accuracy} decimals={1} suffix="%" /></p>
                  <p className="mt-1 text-[13px] text-slate-400">Static blocklist baseline</p>
                </div>
                <div>
                  <p className="text-3xl font-semibold text-sky-300"><AnimatedNumber value={metrics.zero_day_detection_lift} decimals={1} prefix="+" suffix="%" /></p>
                  <p className="mt-1 text-[13px] text-slate-400">Detection lift</p>
                </div>
                <p className="font-mono text-[11px] text-slate-500 sm:col-span-3">
                  Benchmark evaluation over {metrics.total_zero_day_domains_evaluated.toLocaleString()} labelled zero-day domains, as reported by the ThreatScan API.
                </p>
              </motion.div>
            )}
          </motion.div>
        </section>

        {/* Explainable AI */}
        <section id="explainable" className="mx-auto max-w-7xl scroll-mt-20 px-4 py-20 sm:px-6 lg:px-8">
          <motion.div {...reveal} className="grid items-center gap-12 lg:grid-cols-2">
            <motion.div variants={fadeUp} className="space-y-5">
              <p className="eyebrow">Explainable AI & threat intelligence</p>
              <h2 className="text-3xl font-semibold sm:text-4xl">A verdict you can defend</h2>
              <p className="leading-relaxed text-slate-400">
                Every score comes with its reasons. SHAP attribution shows which signals raised or lowered the risk,
                link forensics break down each URL, and email header analysis exposes spoofed senders.
              </p>
              <ul className="space-y-3 text-sm text-slate-300">
                {['Per-clue threat impact, in plain language', 'Entropy, TLD, domain age and brand-mismatch checks for every link', 'SPF, DMARC, Reply-To and Return-Path alignment', 'Ask the local AI copilot follow-up questions about any scan'].map((t) => (
                  <li key={t} className="flex gap-3"><ScanSearch className="mt-0.5 size-4 shrink-0 text-sky-300" />{t}</li>
                ))}
              </ul>
            </motion.div>
            <motion.div variants={fadeUp} className="panel space-y-3 p-5 sm:p-6">
              <p className="eyebrow">Example link forensics</p>
              <p className="truncate rounded-lg border border-line bg-ink-950/60 px-3 py-2 font-mono text-[12.5px] text-slate-300">https://sbi-kyc-verification.top/login</p>
              <div className="grid grid-cols-2 gap-2.5">
                {[
                  { k: 'Shannon entropy', v: '3.94', note: 'High randomness', bad: true },
                  { k: 'Domain age', v: '4 days', note: 'Live RDAP', bad: true },
                  { k: 'Suspicious TLD', v: '.top', note: 'High-risk extension', bad: true },
                  { k: 'SSL certificate', v: 'Valid', note: 'Not a trust signal alone', bad: false },
                ].map((r) => (
                  <div key={r.k} className="rounded-xl border border-line bg-white/[0.02] p-3">
                    <p className="text-[11px] text-slate-500">{r.k}</p>
                    <p className={cn('mt-0.5 font-mono text-sm font-medium', r.bad ? 'text-rose-300' : 'text-slate-200')}>{r.v}</p>
                    <p className="text-[11px] text-slate-500">{r.note}</p>
                  </div>
                ))}
              </div>
            </motion.div>
          </motion.div>
        </section>

        {/* Technology */}
        <section id="technology" className="mx-auto max-w-7xl scroll-mt-20 px-4 pb-20 sm:px-6 lg:px-8">
          <motion.div {...reveal} className="space-y-10">
            <motion.div variants={fadeUp} className="max-w-2xl space-y-3">
              <p className="eyebrow">Technology</p>
              <h2 className="text-3xl font-semibold sm:text-4xl">Built for analysts, runs on your stack</h2>
            </motion.div>
            <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
              {tech.map((t) => (
                <motion.div key={t.title} variants={fadeUp} className="panel panel-interactive group flex gap-4 p-5">
                  <span className="flex size-10 shrink-0 items-center justify-center rounded-xl border border-line bg-white/[0.04] text-sky-300 transition-transform duration-300 group-hover:scale-110">
                    <t.icon className="size-5" />
                  </span>
                  <div>
                    <h3 className="text-[15px] font-semibold">{t.title}</h3>
                    <p className="mt-1 text-[13px] leading-relaxed text-slate-400">{t.body}</p>
                  </div>
                </motion.div>
              ))}
            </div>
          </motion.div>
        </section>

        {/* CTA */}
        <section className="mx-auto max-w-7xl px-4 pb-24 sm:px-6 lg:px-8">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.6 }}
            className="relative overflow-hidden rounded-3xl border border-sky-400/20 bg-gradient-to-br from-sky-500/[0.12] via-ink-850 to-ink-900 p-8 text-center sm:p-14"
          >
            <div className="grid-backdrop absolute inset-0 opacity-50 [mask-image:radial-gradient(ellipse_at_center,black,transparent_75%)]" />
            <div className="relative space-y-5">
              <h2 className="text-3xl font-semibold sm:text-4xl">Got a message that feels off?</h2>
              <p className="mx-auto max-w-lg text-slate-400">Paste it in. You'll get a risk score, the reasons behind it, and what to do next.</p>
              <Button size="lg" iconRight={ArrowRight} onClick={getStarted}>Create your account</Button>
            </div>
          </motion.div>
        </section>
      </main>

      <footer className="relative border-t border-line/60">
        <div className="mx-auto flex max-w-7xl flex-col items-center justify-between gap-4 px-4 py-8 text-[13px] text-slate-500 sm:flex-row sm:px-6 lg:px-8">
          <Logo className="opacity-80" />
          <p>Multi-channel phishing, smishing and quishing detection.</p>
          <button onClick={signIn} className="transition hover:text-white">Sign in →</button>
        </div>
      </footer>
    </div>
  );
};
