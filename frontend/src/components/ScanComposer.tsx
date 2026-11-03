import React, { useState } from 'react';
import type { ChannelType } from '../types/scan';
import { 
  Mail, 
  MessageSquare, 
  PhoneCall, 
  QrCode, 
  UploadCloud, 
  Sparkles, 
  CheckCircle2, 
  Image as ImageIcon,
  ShieldCheck,
  Forward,
  Package
} from 'lucide-react';

interface ScanComposerProps {
  onScanSubmit: (
    channel: ChannelType,
    content?: string,
    file?: File,
    meta?: {
      is_forwarded_many_times?: boolean;
      is_group_chat?: boolean;
      has_apk_attachment?: boolean;
      email_subject?: string;
      email_sender?: string;
    }
  ) => void;
  loading: boolean;
}

export const ScanComposer: React.FC<ScanComposerProps> = ({ onScanSubmit, loading }) => {
  const [channel, setChannel] = useState<ChannelType>('email');
  const [content, setContent] = useState<string>('');
  const [file, setFile] = useState<File | null>(null);
  const [dragOver, setDragOver] = useState<boolean>(false);

  // Email structured fields
  const [emailMode, setEmailMode] = useState<'raw' | 'structured'>('raw');
  const [emailSender, setEmailSender] = useState<string>('');
  const [emailSubject, setEmailSubject] = useState<string>('');

  // WhatsApp Badges
  const [isForwardedManyTimes, setIsForwardedManyTimes] = useState<boolean>(false);
  const [hasApkAttachment, setHasApkAttachment] = useState<boolean>(false);

  const channelOptions: { id: ChannelType; label: string; sub: string; icon: React.ComponentType<{ className?: string }> }[] = [
    { id: 'email', label: 'Email Threat', sub: 'SPF/DKIM & Headers', icon: Mail },
    { id: 'sms', label: 'SMS Smishing', sub: 'Multilingual Intent', icon: MessageSquare },
    { id: 'whatsapp', label: 'WhatsApp Scam', sub: 'Forwards & APK Links', icon: PhoneCall },
    { id: 'qr', label: 'QR Code Quishing', sub: 'CV Matrix Decode', icon: QrCode },
  ];

  const handleFileDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setDragOver(false);
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      setFile(e.dataTransfer.files[0]);
    }
  };

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      setFile(e.target.files[0]);
    }
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (loading) return;

    if (channel === 'qr') {
      if (!file && !content.trim()) return;
      onScanSubmit('qr', content.trim() || undefined, file || undefined);
    } else if (channel === 'email') {
      if (emailMode === 'structured') {
        const fullPayload = `From: ${emailSender}\nSubject: ${emailSubject}\n\n${content}`;
        onScanSubmit('email', fullPayload, undefined, { email_sender: emailSender, email_subject: emailSubject });
      } else {
        if (!content.trim()) return;
        onScanSubmit('email', content.trim());
      }
    } else if (channel === 'whatsapp') {
      if (!content.trim()) return;
      onScanSubmit('whatsapp', content.trim(), undefined, {
        is_forwarded_many_times: isForwardedManyTimes,
        has_apk_attachment: hasApkAttachment,
      });
    } else {
      if (!content.trim()) return;
      onScanSubmit(channel, content.trim());
    }
  };

  const samplePrompts: Record<ChannelType, { title: string; text: string; sender?: string; subject?: string }[]> = {
    email: [
      {
        title: 'State Bank KYC Phishing Email',
        sender: 'support@sbi-online-kyc.xyz',
        subject: 'URGENT: Your SBI Bank Account is Suspended - Update KYC Immediately',
        text: 'From: "State Bank of India" <support@sbi-online-kyc.xyz>\nReply-To: <attacker882@gmail.com>\nSubject: URGENT: Your SBI Bank Account is Suspended - Update KYC Immediately\nReceived-SPF: fail\n\nDear Customer, your netbanking access is temporarily locked due to unlinked PAN card. Click here to verify your identity now: https://sbi-kyc-verification.top/login. Failure to update within 24 hours will lead to permanent account deactivation.'
      },
      {
        title: 'Workplace HR Tax W-2 Email',
        sender: 'hr@company-internal.com',
        subject: '2026 Annual Tax W-2 Form Review',
        text: 'From: "Internal HR Portal" <hr@company-internal.com>\nSubject: 2026 Annual Tax W-2 Form Review\nReceived-SPF: pass\n\nDear Employee, please log into your internal HR intranet dashboard to review your 2026 tax documents. If you have any payroll questions, contact hr@company-internal.com.'
      }
    ],
    sms: [
      {
        title: 'Electricity Bill Cut Warning (Hinglish/Hindi)',
        text: 'Dear Customer, your electricity power connection will be disconnected tonight at 9:30 PM from the electricity office because your last month bill was not updated. Please immediately contact our electricity officer at 9876543210 or update bill here: http://bit.ly/bijli-pay-bill'
      },
      {
        title: 'Bank Account Blocked / OTP Alert (Gujarati)',
        text: 'પ્રિય ગ્રાહક, તમારું બેંક એકાઉન્ટ અસ્થાયી રીતે સ્થગિત કરવામાં આવ્યું છે. ચકાસણી માટે તરત જ તમારી ઓળખ ચકાસો અને ઓટીપી શેર કરો: https://sbi-secure-update.xyz'
      }
    ],
    whatsapp: [
      {
        title: 'Work From Home Video Liking Scam + APK',
        text: 'Congratulations! Earn Rs. 3000 to 5000 daily from home by simply subscribing to YouTube channels! Download our official task tracking app: http://task-reward.top/download_app.apk and join our VIP Telegram group.'
      },
      {
        title: 'KBC 25 Lakh Lottery Winner Chain Message',
        text: 'Aapka number KBC lucky draw me select hua hai aur aapne jeete hai 25 LAKH RUPEES! Yeh message 10 dosto ko forward kare aur lottery claiming officer se baat karne ke liye click kare: http://kbc-lottery-claim.icu'
      }
    ],
    qr: [
      {
        title: 'Suspicious Parking / Gift Card QR URL',
        text: 'https://pay-gift-card.top/login'
      }
    ]
  };

  return (
    <div className="bg-white rounded-3xl border border-slate-200 shadow-card p-6 sm:p-8 space-y-6">
      
      {/* ─── 1. Channel Selector Tabs ─── */}
      <div>
        <label className="block text-xs font-bold text-slate-500 uppercase tracking-wider font-heading mb-3">
          Select Threat Channel
        </label>
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-3">
          {channelOptions.map((opt) => {
            const Icon = opt.icon;
            const isSelected = channel === opt.id;
            return (
              <button
                key={opt.id}
                type="button"
                onClick={() => {
                  setChannel(opt.id);
                  setFile(null);
                  setContent('');
                }}
                className={`p-4 rounded-2xl border text-left transition-all duration-200 flex flex-col justify-between ${
                  isSelected
                    ? 'bg-blue-50/80 border-blue-600 ring-2 ring-blue-600/10 shadow-sm'
                    : 'bg-slate-50/70 hover:bg-slate-100/80 border-slate-200 text-slate-700'
                }`}
              >
                <div className="flex items-center justify-between mb-2">
                  <div className={`w-8 h-8 rounded-xl flex items-center justify-center ${
                    isSelected ? 'bg-blue-600 text-white' : 'bg-white text-slate-600 border border-slate-200'
                  }`}>
                    <Icon className="w-4 h-4" />
                  </div>
                  {isSelected && (
                    <span className="w-2 h-2 rounded-full bg-blue-600 animate-pulse" />
                  )}
                </div>
                <div>
                  <h4 className={`text-xs font-bold font-heading ${isSelected ? 'text-blue-900' : 'text-slate-900'}`}>
                    {opt.label}
                  </h4>
                  <p className="text-[11px] text-slate-500 line-clamp-1">{opt.sub}</p>
                </div>
              </button>
            );
          })}
        </div>
      </div>

      <form onSubmit={handleSubmit} className="space-y-6">
        
        {/* ─── 2. Channel Specific Input Forms ─── */}
        
        {/* A. QR Code Scanner View */}
        {channel === 'qr' && (
          <div className="space-y-4">
            <div
              onDragOver={(e) => { e.preventDefault(); setDragOver(true); }}
              onDragLeave={() => setDragOver(false)}
              onDrop={handleFileDrop}
              className={`border-2 border-dashed rounded-2xl p-8 text-center transition-all ${
                dragOver
                  ? 'border-blue-500 bg-blue-50/50'
                  : 'border-slate-300 bg-slate-50/50 hover:bg-slate-50'
              }`}
            >
              <div className="w-16 h-16 rounded-2xl bg-blue-100/70 text-blue-600 flex items-center justify-center mx-auto mb-3">
                <UploadCloud className="w-8 h-8" />
              </div>
              <h4 className="text-sm font-bold text-slate-900 font-heading">
                Upload or Drop QR Code Image
              </h4>
              <p className="text-xs text-slate-500 mt-1 max-w-sm mx-auto">
                Supports PNG, JPEG, WEBP formats. Image will undergo OpenCV contrast binarization &amp; PyZbar matrix decoding.
              </p>

              <div className="mt-4">
                <label className="inline-flex items-center space-x-2 px-4 py-2 bg-white border border-slate-300 hover:border-slate-400 text-slate-700 rounded-xl text-xs font-semibold cursor-pointer shadow-sm transition-colors">
                  <ImageIcon className="w-3.5 h-3.5 text-blue-600" />
                  <span>Choose Image File</span>
                  <input type="file" accept="image/*" onChange={handleFileChange} className="hidden" />
                </label>
              </div>

              {file && (
                <div className="mt-4 inline-flex items-center space-x-2 px-3 py-1.5 rounded-lg bg-emerald-50 border border-emerald-200 text-xs text-emerald-800 font-medium font-mono">
                  <CheckCircle2 className="w-4 h-4 text-emerald-600" />
                  <span>Selected: {file.name} ({(file.size / 1024).toFixed(1)} KB)</span>
                </div>
              )}
            </div>

            <div className="flex items-center space-x-3 text-xs text-slate-400">
              <div className="h-px bg-slate-200 flex-1" />
              <span>OR ENTER DECODED URL MANUALLY</span>
              <div className="h-px bg-slate-200 flex-1" />
            </div>

            <input
              type="text"
              value={content}
              onChange={(e) => setContent(e.target.value)}
              placeholder="e.g. https://qr-pay-auth.xyz/verify?token=..."
              className="w-full px-4 py-3 bg-slate-50 border border-slate-200 rounded-xl text-xs font-mono text-slate-900 placeholder-slate-400 focus:bg-white focus:border-blue-600 focus:ring-2 focus:ring-blue-600/10 focus:outline-none transition-all"
            />
          </div>
        )}

        {/* B. Email Scanner View */}
        {channel === 'email' && (
          <div className="space-y-4">
            <div className="flex items-center justify-between">
              <span className="text-xs font-semibold text-slate-600 font-mono">Input Format Mode:</span>
              <div className="flex items-center space-x-1 bg-slate-100 p-1 rounded-xl border border-slate-200">
                <button
                  type="button"
                  onClick={() => setEmailMode('raw')}
                  className={`px-3 py-1 text-xs font-semibold rounded-lg transition-all ${
                    emailMode === 'raw' ? 'bg-white text-blue-600 shadow-sm' : 'text-slate-600 hover:text-slate-900'
                  }`}
                >
                  Raw MIME / Full Email
                </button>
                <button
                  type="button"
                  onClick={() => setEmailMode('structured')}
                  className={`px-3 py-1 text-xs font-semibold rounded-lg transition-all ${
                    emailMode === 'structured' ? 'bg-white text-blue-600 shadow-sm' : 'text-slate-600 hover:text-slate-900'
                  }`}
                >
                  Structured Fields
                </button>
              </div>
            </div>

            {emailMode === 'structured' ? (
              <div className="space-y-3">
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                  <div>
                    <label className="block text-[11px] font-semibold text-slate-600 font-mono mb-1">Sender Email / Display Name</label>
                    <input
                      type="text"
                      value={emailSender}
                      onChange={(e) => setEmailSender(e.target.value)}
                      placeholder='e.g. "HDFC Bank" <alerts@hdfc-verify.xyz>'
                      className="w-full px-3.5 py-2.5 bg-slate-50 border border-slate-200 rounded-xl text-xs font-mono text-slate-900 placeholder-slate-400 focus:bg-white focus:border-blue-600 focus:outline-none"
                    />
                  </div>
                  <div>
                    <label className="block text-[11px] font-semibold text-slate-600 font-mono mb-1">Email Subject Line</label>
                    <input
                      type="text"
                      value={emailSubject}
                      onChange={(e) => setEmailSubject(e.target.value)}
                      placeholder="e.g. URGENT: NetBanking Password Reset Required"
                      className="w-full px-3.5 py-2.5 bg-slate-50 border border-slate-200 rounded-xl text-xs text-slate-900 placeholder-slate-400 focus:bg-white focus:border-blue-600 focus:outline-none"
                    />
                  </div>
                </div>

                <div>
                  <label className="block text-[11px] font-semibold text-slate-600 font-mono mb-1">Email Body Content</label>
                  <textarea
                    rows={6}
                    value={content}
                    onChange={(e) => setContent(e.target.value)}
                    placeholder="Paste the plain text or HTML body of the suspicious email here..."
                    className="w-full px-4 py-3 bg-slate-50 border border-slate-200 rounded-xl text-xs text-slate-900 placeholder-slate-400 focus:bg-white focus:border-blue-600 focus:ring-2 focus:ring-blue-600/10 focus:outline-none font-sans"
                  />
                </div>
              </div>
            ) : (
              <div>
                <textarea
                  rows={8}
                  value={content}
                  onChange={(e) => setContent(e.target.value)}
                  placeholder="Paste complete raw email headers and body (including From:, Return-Path:, Received-SPF:, etc.)..."
                  className="w-full px-4 py-3 bg-slate-50 border border-slate-200 rounded-xl text-xs font-mono text-slate-900 placeholder-slate-400 focus:bg-white focus:border-blue-600 focus:ring-2 focus:ring-blue-600/10 focus:outline-none transition-all leading-relaxed"
                />
              </div>
            )}
          </div>
        )}

        {/* C. SMS Smishing View */}
        {channel === 'sms' && (
          <div className="space-y-3">
            <div className="flex items-center justify-between">
              <label className="text-xs font-semibold text-slate-600 font-mono">SMS Text Message</label>
              <span className="text-[11px] text-cyan-700 bg-cyan-50 px-2 py-0.5 rounded-md border border-cyan-200 font-semibold font-mono">
                Multilingual NLP (English / Hindi / Gujarati / Hinglish)
              </span>
            </div>
            <textarea
              rows={6}
              value={content}
              onChange={(e) => setContent(e.target.value)}
              placeholder="Paste suspicious SMS text (e.g., 'Dear customer, your bank KYC has expired. Update immediately at http://...')"
              className="w-full px-4 py-3 bg-slate-50 border border-slate-200 rounded-xl text-xs text-slate-900 placeholder-slate-400 focus:bg-white focus:border-blue-600 focus:ring-2 focus:ring-blue-600/10 focus:outline-none transition-all leading-relaxed"
            />
          </div>
        )}

        {/* D. WhatsApp Scam View */}
        {channel === 'whatsapp' && (
          <div className="space-y-4">
            <div className="flex items-center justify-between">
              <label className="text-xs font-semibold text-slate-600 font-mono">WhatsApp Message Payload</label>
              <span className="text-[11px] text-emerald-700 bg-emerald-50 px-2 py-0.5 rounded-md border border-emerald-200 font-semibold font-mono">
                Social Engineering &amp; APK Scanner
              </span>
            </div>

            <textarea
              rows={6}
              value={content}
              onChange={(e) => setContent(e.target.value)}
              placeholder="Paste WhatsApp message text (lottery wins, investment groups, APK download links)..."
              className="w-full px-4 py-3 bg-slate-50 border border-slate-200 rounded-xl text-xs text-slate-900 placeholder-slate-400 focus:bg-white focus:border-blue-600 focus:ring-2 focus:ring-blue-600/10 focus:outline-none transition-all"
            />

            {/* WhatsApp Forensic Context Badges */}
            <div className="p-3 bg-slate-50 rounded-xl border border-slate-200 space-y-2">
              <span className="text-[11px] font-bold text-slate-600 font-heading">Metadata Indicators:</span>
              <div className="flex flex-wrap gap-2">
                <button
                  type="button"
                  onClick={() => setIsForwardedManyTimes(!isForwardedManyTimes)}
                  className={`inline-flex items-center space-x-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold border transition-all ${
                    isForwardedManyTimes
                      ? 'bg-rose-50 border-rose-300 text-rose-700'
                      : 'bg-white border-slate-200 text-slate-600 hover:bg-slate-100'
                  }`}
                >
                  <Forward className="w-3.5 h-3.5" />
                  <span>Forwarded Many Times (+15 Risk)</span>
                </button>

                <button
                  type="button"
                  onClick={() => setHasApkAttachment(!hasApkAttachment)}
                  className={`inline-flex items-center space-x-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold border transition-all ${
                    hasApkAttachment
                      ? 'bg-rose-50 border-rose-300 text-rose-700'
                      : 'bg-white border-slate-200 text-slate-600 hover:bg-slate-100'
                  }`}
                >
                  <Package className="w-3.5 h-3.5" />
                  <span>Has .APK File / Attachment (+25 Risk)</span>
                </button>
              </div>
            </div>
          </div>
        )}

        {/* ─── 3. Quick Load Test Samples ─── */}
        {samplePrompts[channel] && (
          <div className="pt-2 border-t border-slate-100">
            <div className="flex items-center space-x-2 text-[11px] text-slate-500 font-semibold font-mono mb-2">
              <Sparkles className="w-3.5 h-3.5 text-blue-600" />
              <span>Load Test Case Samples:</span>
            </div>
            <div className="flex flex-wrap gap-2">
              {samplePrompts[channel].map((sample, idx) => (
                <button
                  key={idx}
                  type="button"
                  onClick={() => {
                    setContent(sample.text);
                    if (sample.sender) setEmailSender(sample.sender);
                    if (sample.subject) setEmailSubject(sample.subject);
                  }}
                  className="px-3 py-1 rounded-lg bg-slate-100 hover:bg-slate-200 border border-slate-200 text-[11px] font-semibold text-slate-700 transition-colors font-mono"
                >
                  {sample.title}
                </button>
              ))}
            </div>
          </div>
        )}

        {/* ─── 4. Submit Button ─── */}
        <div className="flex justify-end pt-2">
          <button
            type="submit"
            disabled={loading || (channel === 'qr' ? (!file && !content.trim()) : !content.trim())}
            className="inline-flex items-center space-x-2 px-6 py-3 bg-blue-600 hover:bg-blue-700 text-white font-bold text-xs rounded-xl shadow-lg shadow-blue-600/25 transition-all disabled:opacity-50 disabled:cursor-not-allowed active:scale-95"
          >
            {loading ? (
              <>
                <span className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin" />
                <span>Running ML Threat Analysis...</span>
              </>
            ) : (
              <>
                <ShieldCheck className="w-4 h-4" />
                <span>Analyze Threat Payload</span>
              </>
            )}
          </button>
        </div>

      </form>
    </div>
  );
};
