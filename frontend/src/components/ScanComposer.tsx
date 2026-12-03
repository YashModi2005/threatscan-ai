import React, { useEffect, useRef, useState } from 'react';
import { AnimatePresence, motion } from 'framer-motion';
import { CloudUpload, Eraser, Forward, ImageUp, Package, ScanSearch, Sparkles, X } from 'lucide-react';
import type { ChannelType } from '../types/scan';
import type { api } from '../services/api';
import { CHANNELS, cn } from '../lib/ui';
import { Button } from './ui/Button';
import { InputField, TextAreaField } from './ui/InputField';
import { SegmentedTabs } from './ui/SegmentedTabs';
import { AlertSlot } from './ui/States';

type ScanMeta = Parameters<typeof api.submitScan>[3];

interface ScanComposerProps {
  onScanSubmit: (channel: ChannelType, content?: string, file?: File, meta?: ScanMeta) => void;
  loading: boolean;
}

const channelOptions: { id: ChannelType; sub: string }[] = [
  { id: 'email', sub: 'Headers, SPF & links' },
  { id: 'sms', sub: 'Multilingual smishing' },
  { id: 'whatsapp', sub: 'Forwards & APK lures' },
  { id: 'qr', sub: 'Decode & inspect URL' },
];

const samplePrompts: Record<ChannelType, { title: string; text: string; sender?: string; subject?: string }[]> = {
  email: [
    {
      title: 'Bank KYC phishing',
      sender: 'support@sbi-online-kyc.xyz',
      subject: 'URGENT: Your SBI Bank Account is Suspended - Update KYC Immediately',
      text: 'From: "State Bank of India" <support@sbi-online-kyc.xyz>\nReply-To: <attacker882@gmail.com>\nSubject: URGENT: Your SBI Bank Account is Suspended - Update KYC Immediately\nReceived-SPF: fail\n\nDear Customer, your netbanking access is temporarily locked due to unlinked PAN card. Click here to verify your identity now: https://sbi-kyc-verification.top/login. Failure to update within 24 hours will lead to permanent account deactivation.',
    },
    {
      title: 'Internal HR notice',
      sender: 'hr@company-internal.com',
      subject: '2026 Annual Tax W-2 Form Review',
      text: 'From: "Internal HR Portal" <hr@company-internal.com>\nSubject: 2026 Annual Tax W-2 Form Review\nReceived-SPF: pass\n\nDear Employee, please log into your internal HR intranet dashboard to review your 2026 tax documents. If you have any payroll questions, contact hr@company-internal.com.',
    },
  ],
  sms: [
    {
      title: 'Electricity cut-off',
      text: 'Dear Customer, your electricity power connection will be disconnected tonight at 9:30 PM from the electricity office because your last month bill was not updated. Please immediately contact our electricity officer at 9876543210 or update bill here: http://bit.ly/bijli-pay-bill',
    },
    {
      title: 'Bank block (Gujarati)',
      text: 'પ્રિય ગ્રાહક, તમારું બેંક એકાઉન્ટ અસ્થાયી રીતે સ્થગિત કરવામાં આવ્યું છે. ચકાસણી માટે તરત જ તમારી ઓળખ ચકાસો અને ઓટીપી શેર કરો: https://sbi-secure-update.xyz',
    },
  ],
  whatsapp: [
    {
      title: 'Task scam + APK',
      text: 'Congratulations! Earn Rs. 3000 to 5000 daily from home by simply subscribing to YouTube channels! Download our official task tracking app: http://task-reward.top/download_app.apk and join our VIP Telegram group.',
    },
    {
      title: 'KBC lottery chain',
      text: 'Aapka number KBC lucky draw me select hua hai aur aapne jeete hai 25 LAKH RUPEES! Yeh message 10 dosto ko forward kare aur lottery claiming officer se baat karne ke liye click kare: http://kbc-lottery-claim.icu',
    },
  ],
  qr: [{ title: 'Gift-card QR URL', text: 'https://pay-gift-card.top/login' }],
};

const Toggle: React.FC<{ active: boolean; onClick: () => void; icon: React.ElementType; label: string; weight: string }> = ({ active, onClick, icon: Icon, label, weight }) => (
  <button
    type="button"
    role="switch"
    aria-checked={active}
    onClick={onClick}
    className={cn(
      'flex flex-1 items-center gap-3 rounded-xl border p-3 text-left transition-all duration-200',
      active ? 'border-rose-400/40 bg-rose-500/10' : 'border-line bg-white/[0.02] hover:border-line-strong hover:bg-white/[0.04]',
    )}
  >
    <Icon className={cn('size-4 shrink-0', active ? 'text-rose-300' : 'text-slate-500')} />
    <span className="min-w-0 flex-1">
      <span className="block text-[13px] font-medium text-slate-200">{label}</span>
      <span className="font-mono text-[11px] text-slate-500">{weight}</span>
    </span>
    <span className={cn('relative h-5 w-9 shrink-0 rounded-full transition-colors', active ? 'bg-rose-400/80' : 'bg-white/10')}>
      <motion.span layout transition={{ type: 'spring', stiffness: 500, damping: 34 }} className={cn('absolute top-0.5 size-4 rounded-full bg-white shadow', active ? 'right-0.5' : 'left-0.5')} />
    </span>
  </button>
);

export const ScanComposer: React.FC<ScanComposerProps> = ({ onScanSubmit, loading }) => {
  const [channel, setChannel] = useState<ChannelType>('email');
  const [content, setContent] = useState('');
  const [file, setFile] = useState<File | null>(null);
  const [preview, setPreview] = useState<string | null>(null);
  const [dragOver, setDragOver] = useState(false);
  const [emailMode, setEmailMode] = useState<'raw' | 'structured'>('raw');
  const [emailSender, setEmailSender] = useState('');
  const [emailSubject, setEmailSubject] = useState('');
  const [isForwardedManyTimes, setIsForwardedManyTimes] = useState(false);
  const [hasApkAttachment, setHasApkAttachment] = useState(false);
  const [validation, setValidation] = useState<string | null>(null);
  const fileInput = useRef<HTMLInputElement>(null);

  useEffect(() => {
    if (!file) { setPreview(null); return; }
    const url = URL.createObjectURL(file);
    setPreview(url);
    return () => URL.revokeObjectURL(url);
  }, [file]);

  const acceptFile = (f: File | undefined) => {
    if (!f) return;
    // Mirrors the server's checks (it re-validates the actual bytes) so users get instant feedback
    if (!/^image\/(png|jpe?g|gif|webp|bmp)$/.test(f.type)) return setValidation('Choose a PNG, JPEG, GIF, WEBP or BMP image.');
    if (f.size > 5 * 1024 * 1024) return setValidation('Image is too large (max 5 MB).');
    setValidation(null);
    setFile(f);
  };

  const clear = () => {
    setContent(''); setFile(null); setEmailSender(''); setEmailSubject('');
    setIsForwardedManyTimes(false); setHasApkAttachment(false); setValidation(null);
    if (fileInput.current) fileInput.current.value = '';
  };

  const switchChannel = (id: ChannelType) => {
    setChannel(id);
    setFile(null);
    setContent('');
    setValidation(null);
  };

  const canSubmit = channel === 'qr' ? !!file || !!content.trim() : !!content.trim();

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (loading) return;
    if (!canSubmit) {
      return setValidation(channel === 'qr' ? 'Upload a QR image or paste the decoded URL.' : 'Paste the message content to analyze.');
    }
    setValidation(null);
    if (channel === 'qr') {
      onScanSubmit('qr', content.trim() || undefined, file || undefined);
    } else if (channel === 'email') {
      if (emailMode === 'structured') {
        const fullPayload = `From: ${emailSender}\nSubject: ${emailSubject}\n\n${content}`;
        onScanSubmit('email', fullPayload, undefined, { email_sender: emailSender, email_subject: emailSubject });
      } else {
        onScanSubmit('email', content.trim());
      }
    } else if (channel === 'whatsapp') {
      onScanSubmit('whatsapp', content.trim(), undefined, { is_forwarded_many_times: isForwardedManyTimes, has_apk_attachment: hasApkAttachment });
    } else {
      onScanSubmit(channel, content.trim());
    }
  };

  return (
    <form onSubmit={handleSubmit} className="panel overflow-hidden">
      {/* Channel selector */}
      <div className="border-b border-line p-4 sm:p-5">
        <p className="mb-3 text-[13px] font-medium text-slate-400">Channel</p>
        <div role="radiogroup" aria-label="Threat channel" className="grid grid-cols-2 gap-2.5 lg:grid-cols-4">
          {channelOptions.map((opt) => {
            const meta = CHANNELS[opt.id];
            const Icon = meta.icon;
            const active = channel === opt.id;
            return (
              <button
                key={opt.id}
                type="button"
                role="radio"
                aria-checked={active}
                aria-label={meta.label}
                onClick={() => switchChannel(opt.id)}
                className={cn(
                  'group relative isolate flex items-center gap-3 rounded-xl border p-3 text-left transition-colors duration-200',
                  active ? 'border-sky-400/40' : 'border-line hover:border-line-strong hover:bg-white/[0.03]',
                )}
              >
                {active && (
                  <motion.span layoutId="channel-active" transition={{ type: 'spring', stiffness: 420, damping: 36 }} className="absolute inset-0 -z-10 rounded-xl bg-gradient-to-br from-sky-400/[0.14] to-blue-600/[0.06] shadow-[0_0_28px_-10px_rgb(56_189_248/0.7)]" />
                )}
                <span className={cn('flex size-9 shrink-0 items-center justify-center rounded-lg border transition-transform duration-300 group-hover:scale-105', active ? 'border-sky-400/40 bg-sky-400/15' : 'border-line bg-white/[0.04]')}>
                  <Icon className={cn('size-[18px]', active ? 'text-sky-200' : meta.tint)} />
                </span>
                <span className="min-w-0">
                  <span className={cn('block text-[13.5px] font-medium', active ? 'text-white' : 'text-slate-200')}>{meta.label}</span>
                  <span className="block truncate text-[11.5px] text-slate-500">{opt.sub}</span>
                </span>
              </button>
            );
          })}
        </div>
      </div>

      {/* Channel-specific input */}
      <div className="p-4 sm:p-5">
        <AnimatePresence mode="wait" initial={false}>
          <motion.div key={channel} initial={{ opacity: 0, y: 8 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0, y: -8 }} transition={{ duration: 0.2 }} className="space-y-4">
            {channel === 'email' && (
              <>
                <div className="flex flex-wrap items-center justify-between gap-3">
                  <p className="text-[13px] text-slate-400">Paste the full raw email for header analysis, or fill in fields.</p>
                  <SegmentedTabs size="sm" value={emailMode} onChange={setEmailMode} ariaLabel="Email input format" options={[{ value: 'raw', label: 'Raw email' }, { value: 'structured', label: 'Fields' }]} />
                </div>
                {emailMode === 'structured' ? (
                  <div className="space-y-3.5">
                    <div className="grid gap-3.5 sm:grid-cols-2">
                      <InputField label="Sender" value={emailSender} onChange={(e) => setEmailSender(e.target.value)} placeholder='"HDFC Bank" <alerts@hdfc-verify.xyz>' className="font-mono text-[13px]" />
                      <InputField label="Subject" value={emailSubject} onChange={(e) => setEmailSubject(e.target.value)} placeholder="URGENT: NetBanking password reset" />
                    </div>
                    <TextAreaField label="Body" rows={7} value={content} onChange={(e) => setContent(e.target.value)} placeholder="Paste the plain-text or HTML body of the email…" />
                  </div>
                ) : (
                  <TextAreaField
                    rows={10}
                    value={content}
                    onChange={(e) => setContent(e.target.value)}
                    placeholder={'From: "Bank" <alerts@example.top>\nReply-To: ...\nReceived-SPF: fail\n\nDear customer, ...'}
                    className="font-mono text-[13px]"
                    aside={<span className="font-mono text-[11px] text-slate-500">{content.length.toLocaleString()} chars</span>}
                    label="Raw email (headers + body)"
                  />
                )}
              </>
            )}

            {channel === 'sms' && (
              <TextAreaField
                label="SMS text"
                rows={7}
                value={content}
                onChange={(e) => setContent(e.target.value)}
                placeholder="Dear customer, your bank KYC has expired. Update immediately at http://…"
                aside={<span className="rounded-md border border-cyan-400/25 bg-cyan-400/10 px-2 py-0.5 font-mono text-[10.5px] text-cyan-200">EN · HI · GU · Hinglish</span>}
              />
            )}

            {channel === 'whatsapp' && (
              <>
                <TextAreaField label="WhatsApp message" rows={7} value={content} onChange={(e) => setContent(e.target.value)} placeholder="Paste the forwarded message — lottery wins, task rewards, investment groups, APK links…" />
                <div className="space-y-2">
                  <p className="text-[13px] font-medium text-slate-400">Message metadata</p>
                  <div className="flex flex-col gap-2.5 sm:flex-row">
                    <Toggle active={isForwardedManyTimes} onClick={() => setIsForwardedManyTimes((v) => !v)} icon={Forward} label="Forwarded many times" weight="+15 risk weight" />
                    <Toggle active={hasApkAttachment} onClick={() => setHasApkAttachment((v) => !v)} icon={Package} label="Contains .APK attachment" weight="+25 risk weight" />
                  </div>
                </div>
              </>
            )}

            {channel === 'qr' && (
              <>
                <div
                  onDragOver={(e) => { e.preventDefault(); setDragOver(true); }}
                  onDragLeave={() => setDragOver(false)}
                  onDrop={(e) => { e.preventDefault(); setDragOver(false); acceptFile(e.dataTransfer.files?.[0]); }}
                  className={cn(
                    'relative overflow-hidden rounded-2xl border-2 border-dashed transition-all duration-200',
                    dragOver ? 'scale-[1.01] border-sky-400 bg-sky-400/[0.08]' : 'border-line-strong bg-white/[0.02] hover:border-sky-400/40',
                  )}
                >
                  <AnimatePresence mode="wait" initial={false}>
                    {file && preview ? (
                      <motion.div key="preview" initial={{ opacity: 0, scale: 0.98 }} animate={{ opacity: 1, scale: 1 }} exit={{ opacity: 0 }} className="flex flex-col items-center gap-4 p-5 sm:flex-row">
                        <div className="relative size-36 shrink-0 overflow-hidden rounded-xl border border-line bg-white p-2">
                          <img src={preview} alt="Selected QR code" className="size-full object-contain" />
                          <span className="pointer-events-none absolute inset-x-0 h-1/3 bg-gradient-to-b from-transparent via-sky-400/40 to-transparent animate-scan-line" />
                        </div>
                        <div className="min-w-0 flex-1 space-y-1 text-center sm:text-left">
                          <p className="truncate text-sm font-medium text-white">{file.name}</p>
                          <p className="font-mono text-xs text-slate-500">{(file.size / 1024).toFixed(1)} KB · {file.type.replace('image/', '').toUpperCase()}</p>
                          <p className="text-xs text-slate-400">The server decodes this image with OpenCV + PyZbar, then inspects the URL.</p>
                        </div>
                        <Button type="button" variant="ghost" size="sm" icon={X} onClick={() => { setFile(null); if (fileInput.current) fileInput.current.value = ''; }}>Remove</Button>
                      </motion.div>
                    ) : (
                      <motion.label key="drop" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} className="flex cursor-pointer flex-col items-center gap-3 px-6 py-10 text-center">
                        <motion.span animate={dragOver ? { y: -4, scale: 1.08 } : { y: 0, scale: 1 }} className="flex size-14 items-center justify-center rounded-2xl border border-sky-400/25 bg-sky-400/10 text-sky-300">
                          <CloudUpload className="size-7" />
                        </motion.span>
                        <span className="text-sm font-medium text-white">{dragOver ? 'Drop to upload' : 'Drop a QR code image here'}</span>
                        <span className="text-xs text-slate-500">PNG, JPEG, GIF, WEBP or BMP · max 5 MB · or<span className="text-sky-300 underline-offset-2 hover:underline">browse files</span></span>
                        <input ref={fileInput} type="file" accept="image/png,image/jpeg,image/gif,image/webp,image/bmp" onChange={(e) => acceptFile(e.target.files?.[0])} className="sr-only" />
                      </motion.label>
                    )}
                  </AnimatePresence>
                </div>
                <div className="flex items-center gap-3 text-xs text-slate-500">
                  <span className="h-px flex-1 bg-line" /> or paste the decoded URL <span className="h-px flex-1 bg-line" />
                </div>
                <InputField icon={ImageUp} value={content} onChange={(e) => setContent(e.target.value)} placeholder="https://qr-pay-auth.xyz/verify?token=…" className="font-mono text-[13px]" />
              </>
            )}
          </motion.div>
        </AnimatePresence>

        <AlertSlot tone="error" message={validation} onDismiss={() => setValidation(null)} className="mt-4" />
      </div>

      {/* Samples + actions */}
      <div className="flex flex-col gap-4 border-t border-line bg-ink-950/30 p-4 sm:p-5 lg:flex-row lg:items-center lg:justify-between">
        <div className="flex min-w-0 flex-wrap items-center gap-2">
          <span className="flex items-center gap-1.5 text-xs text-slate-500"><Sparkles className="size-3.5 text-sky-300" /> Try a sample:</span>
          {samplePrompts[channel].map((s) => (
            <button
              key={s.title}
              type="button"
              onClick={() => {
                setContent(s.text);
                if (s.sender) setEmailSender(s.sender);
                if (s.subject) setEmailSubject(s.subject);
                setValidation(null);
              }}
              className="rounded-lg border border-line bg-white/[0.03] px-2.5 py-1 text-xs text-slate-300 transition hover:-translate-y-px hover:border-sky-400/40 hover:text-white"
            >
              {s.title}
            </button>
          ))}
        </div>
        <div className="flex shrink-0 gap-2">
          <Button type="button" variant="ghost" icon={Eraser} onClick={clear} disabled={loading}>Clear</Button>
          <Button type="submit" icon={ScanSearch} loading={loading} disabled={!canSubmit} className="flex-1 lg:flex-none">
            {loading ? 'Analyzing…' : 'Analyze threat'}
          </Button>
        </div>
      </div>
    </form>
  );
};
