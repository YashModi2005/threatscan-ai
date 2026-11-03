import React, { useState } from 'react';
import type { ScanResponse, RiskTier } from '../types/scan';
import { 
  AlertTriangle, 
  ShieldCheck, 
  ShieldAlert, 
  Cpu, 
  AlertOctagon,
  Bot,
  Send,
  Loader2,
  CheckCircle2
} from 'lucide-react';
import { HeaderAnalysisView } from './HeaderAnalysisView';
import { LinkThreatView } from './LinkThreatView';
import { ExportButton } from './ExportButton';
import { api } from '../services/api';

interface StagedVerdictRevealProps {
  scan: ScanResponse;
}

export const StagedVerdictReveal: React.FC<StagedVerdictRevealProps> = ({ scan }) => {
  const [activeTab, setActiveTab] = useState<'overview' | 'headers' | 'links'>('overview');

  // Interactive AI Questions state
  const [aiQuestion, setAiQuestion] = useState('');
  const [aiLoading, setAiLoading] = useState(false);
  const [aiQaHistory, setAiQaHistory] = useState<Array<{ question: string; answer: string; source: string }>>([]);

  const handleAskScanAi = async (questionText?: string) => {
    const q = questionText || aiQuestion;
    if (!q.trim() || aiLoading) return;

    setAiLoading(true);
    setAiQuestion('');

    try {
      const fullContextMessage = `[Scan Context: Channel=${scan.channel}, Category=${scan.detected_category}, Tier=${scan.risk_tier}, Score=${scan.risk_score}/100, Text="${scan.raw_input.slice(0, 120)}"] User Question: ${q}`;
      const historyPayload = aiQaHistory.flatMap(item => [
        { role: 'user', content: item.question },
        { role: 'assistant', content: item.answer }
      ]);
      const res = await api.askAssistant(fullContextMessage, historyPayload);
      setAiQaHistory(prev => [...prev, { question: q, answer: res.response, source: res.source }]);
    } catch (err: any) {
      console.error(err);
      setAiQaHistory(prev => [...prev, {
        question: q,
        answer: `⚠️ **Ollama AI Error:** ${err.message || 'Could not connect to local Ollama AI'}. Please verify that Ollama is running on http://localhost:11434`,
        source: "System Error"
      }]);
    } finally {
      setAiLoading(false);
    }
  };

  const getTierTheme = (tier: RiskTier) => {
    switch (tier) {
      case 'Critical':
      case 'CRITICAL' as any:
        return {
          badge: 'bg-rose-50 text-rose-700 border-rose-200',
          gauge: '#DC2626',
          bgBanner: 'bg-rose-50/70 border-rose-200',
          icon: AlertOctagon,
          titleColor: 'text-rose-700'
        };
      case 'High':
      case 'HIGH' as any:
        return {
          badge: 'bg-orange-50 text-orange-700 border-orange-200',
          gauge: '#EA580C',
          bgBanner: 'bg-orange-50/70 border-orange-200',
          icon: ShieldAlert,
          titleColor: 'text-orange-700'
        };
      case 'Medium':
      case 'MEDIUM' as any:
        return {
          badge: 'bg-amber-50 text-amber-700 border-amber-200',
          gauge: '#F59E0B',
          bgBanner: 'bg-amber-50/70 border-amber-200',
          icon: AlertTriangle,
          titleColor: 'text-amber-700'
        };
      case 'Low':
      case 'LOW' as any:
      default:
        return {
          badge: 'bg-emerald-50 text-emerald-700 border-emerald-200',
          gauge: '#16A34A',
          bgBanner: 'bg-emerald-50/70 border-emerald-200',
          icon: ShieldCheck,
          titleColor: 'text-emerald-700'
        };
    }
  };

  const theme = getTierTheme(scan.risk_tier);
  const TierIcon = theme.icon;

  const quickQuestions = [
    "What specific risk was detected?",
    "How should I protect my accounts?",
    "Is this a zero-day phishing link?",
    "Why was this risk tier assigned?"
  ];

  return (
    <div className="space-y-6">
      
      {/* ─── 1. Main Verdict Header Card ─── */}
      <div className="rounded-3xl border border-slate-200 p-6 sm:p-8 shadow-card bg-white transition-all">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-6 pb-6 border-b border-slate-100">
          
          {/* Left: Summary */}
          <div className="space-y-3">
            <div className="flex items-center space-x-2.5">
              <span className="text-xs font-mono font-bold text-slate-500 uppercase tracking-wider">
                Threat Forensics Result
              </span>
              <span className="text-slate-300">•</span>
              <span className="text-xs font-mono text-slate-500">ID: {scan.id}</span>
              <span className="text-slate-300">•</span>
              <span className="text-xs font-mono uppercase px-2 py-0.5 rounded bg-slate-100 text-slate-700 font-bold">
                {scan.channel}
              </span>
            </div>

            <div className="flex items-center space-x-3">
              <div className={`w-10 h-10 rounded-xl flex items-center justify-center border ${theme.badge}`}>
                <TierIcon className="w-5 h-5" />
              </div>
              <div>
                <h2 className="text-xl sm:text-2xl font-extrabold text-slate-900 font-heading">
                  {scan.detected_category}
                </h2>
                <p className="text-xs text-slate-500 mt-0.5">
                  Analyzed in <span className="font-semibold text-slate-700">{scan.detected_language}</span> language
                </p>
              </div>
            </div>
          </div>

          {/* Right: Risk Gauge & Score Badge */}
          <div className="flex items-center space-x-6 bg-slate-50 p-4 rounded-2xl border border-slate-200 shrink-0">
            {/* SVG Circular Risk Gauge */}
            <div className="relative w-20 h-20 flex items-center justify-center">
              <svg className="w-full h-full transform -rotate-90" viewBox="0 0 36 36">
                <path
                  className="text-slate-200"
                  strokeWidth="3.5"
                  stroke="currentColor"
                  fill="none"
                  d="M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831"
                />
                <path
                  strokeDasharray={`${scan.risk_score}, 100`}
                  stroke={theme.gauge}
                  strokeWidth="3.8"
                  strokeLinecap="round"
                  fill="none"
                  d="M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831"
                />
              </svg>
              <div className="absolute flex flex-col items-center justify-center text-center">
                <span className="text-lg font-black text-slate-900 font-heading leading-none">
                  {Math.round(scan.risk_score)}
                </span>
                <span className="text-[9px] font-mono font-bold text-slate-400">/100</span>
              </div>
            </div>

            <div className="space-y-1">
              <span className={`inline-block px-2.5 py-1 rounded-lg text-xs font-bold font-heading border ${theme.badge}`}>
                {scan.risk_tier.toUpperCase()} TIER
              </span>
              <p className="text-[11px] text-slate-500 font-medium">Hybrid ML Risk Score</p>
            </div>
          </div>

        </div>

        {/* Action Bar (Export & Copy) */}
        <div className="pt-4 flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center space-x-2">
            <button
              onClick={() => setActiveTab('overview')}
              className={`px-3.5 py-1.5 rounded-xl text-xs font-semibold transition-all ${
                activeTab === 'overview'
                  ? 'bg-blue-600 text-white shadow-sm'
                  : 'bg-slate-100 text-slate-700 hover:bg-slate-200'
              }`}
            >
              Overview &amp; Evidence
            </button>
            {scan.link_analysis && scan.link_analysis.length > 0 && (
              <button
                onClick={() => setActiveTab('links')}
                className={`px-3.5 py-1.5 rounded-xl text-xs font-semibold transition-all flex items-center space-x-1.5 ${
                  activeTab === 'links'
                    ? 'bg-blue-600 text-white shadow-sm'
                    : 'bg-slate-100 text-slate-700 hover:bg-slate-200'
                }`}
              >
                <span>Links ({scan.link_analysis.length})</span>
              </button>
            )}
            {scan.header_analysis && (
              <button
                onClick={() => setActiveTab('headers')}
                className={`px-3.5 py-1.5 rounded-xl text-xs font-semibold transition-all flex items-center space-x-1.5 ${
                  activeTab === 'headers'
                    ? 'bg-blue-600 text-white shadow-sm'
                    : 'bg-slate-100 text-slate-700 hover:bg-slate-200'
                }`}
              >
                <span>MIME Headers</span>
              </button>
            )}
          </div>

          <ExportButton scanId={scan.id} />
        </div>
      </div>

      {/* ─── 2. Tab Content Views ─── */}
      {activeTab === 'links' && scan.link_analysis && (
        <div className="bg-white rounded-3xl border border-slate-200 p-6 shadow-card">
          <LinkThreatView links={scan.link_analysis} />
        </div>
      )}

      {activeTab === 'headers' && scan.header_analysis && (
        <div className="bg-white rounded-3xl border border-slate-200 p-6 shadow-card">
          <HeaderAnalysisView analysis={scan.header_analysis} />
        </div>
      )}

      {activeTab === 'overview' && (
        <div className="space-y-6">
          
          {/* AI Risk Factor Breakdown */}
          <div className="bg-white rounded-3xl border border-slate-200 p-6 sm:p-8 shadow-card space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div className="flex items-center space-x-2">
                <Cpu className="w-5 h-5 text-blue-600" />
                <h3 className="text-base font-bold text-slate-900 font-heading">
                  AI Risk Factor &amp; Evidence Breakdown
                </h3>
              </div>
              <span className="text-[11px] font-medium text-slate-600 bg-blue-50 border border-blue-200 px-3 py-1 rounded-full">
                🔍 Step-by-Step Clues Explained
              </span>
            </div>

            <p className="text-xs text-slate-600 leading-relaxed">
              Here is a clear, simple explanation of every clue detected in this message and how it affected your overall safety score. Clues in <strong className="text-rose-600">Red (+ Threat)</strong> raised the risk, while clues in <strong className="text-emerald-600">Green (- Safe)</strong> show normal, legitimate behavior:
            </p>

            <div className="space-y-3 pt-2">
              {scan.shap_explanations && scan.shap_explanations.length > 0 ? (
                scan.shap_explanations.map((shap, idx) => {
                  const isPositive = shap.impact_direction === 'increases_risk' || shap.weight > 0;
                  const weightVal = Math.abs(shap.weight || 20);

                  // Clean & Humanize any technical jargon
                  let title = (shap.feature_name || '').trim().replace(/Suspicious\s+Suspicious/gi, 'Suspicious');
                  let desc = (shap.plain_text || '').trim();

                  if (title.includes('Urgency / Spam Phrasing') || title.includes('Urgent Language') || title.includes('High-Pressure Phrasing')) {
                    title = '⚠️ High-Pressure or Threatening Words Detected';
                  } else if (title.includes('Account Suspension Threat') || title.includes('Account Threat')) {
                    title = '🚨 Urgent Warning Combined with Link (Phishing Trap)';
                  } else if (title.includes('XGBoost') || title.includes('ML URL Forensics') || title.includes('AI Model URL Safety')) {
                    title = isPositive 
                      ? '🚨 Website Link Flagged by AI Safety Model'
                      : '🛡️ Website Link Passed AI Safety Inspection';
                  } else if (title.includes('Zero-Day') || title.includes('Domain Registration')) {
                    title = '🚨 Brand New Website (Registered Under 14 Days Ago)';
                  } else if (title.includes('Hyperlink Text Mismatch') || title.includes('Text Mismatch')) {
                    title = '⚠️ Misleading Link (Display Name Does Not Match Destination)';
                  } else if (title.includes('Email Header Spoofing') || title.includes('Sender Mismatch')) {
                    title = "⚠️ Fake Sender Identity (Email Address Does Not Match Name)";
                  } else if (title.includes('Link Shortener') || title.includes('Shortener Obfuscation')) {
                    title = '⚠️ Hidden Real Address (Link Shortener Detected)';
                  } else if (title.includes('High-Risk TLD') || title.includes('Domain Extension')) {
                    title = '⚠️ Website Uses Suspicious / Cheap Domain Extension';
                  } else if (title.includes('APK Download') || title.includes('Dangerous App')) {
                    title = '🚨 Dangerous Phone App File Attached (.APK)';
                  } else if (title.includes('WhatsApp Viral') || title.includes('Forwarded')) {
                    title = "⚠️ Frequently Forwarded WhatsApp Message";
                  } else if (title.includes('Standard Content') || title.includes('No Suspicious Signals')) {
                    title = '✅ No Suspicious Signals Detected';
                  }

                  if (desc.includes('UCI Phishing Websites dataset') || desc.includes('XGBoost model') || desc.includes('0.0% likely phishing')) {
                    if (!isPositive) {
                      desc = 'Our AI security engine checked the website link structure (spelling, domain name, characters, and length) and found normal characteristics with zero deception indicators. This normal behavior helps lower the overall threat score.';
                    } else {
                      desc = 'Our AI security engine inspected the website link and found structural patterns commonly seen in scam websites (such as deceptive subdomains or suspicious character arrangements).';
                    }
                  } else if (desc.includes("matches high-risk pattern for 'Suspicious Urgency / Spam'") || desc.includes("Suspicious Urgency / Spam")) {
                    desc = "This message uses urgent or threatening language (such as 'account will be blocked', 'immediate action required', or 'update now'). Scammers use this trick to panic people so they act quickly without checking if the message is genuine.";
                  } else if (desc.includes("Unverified external link embedded inside an urgent bank account suspension")) {
                    desc = "This message contains both a threatening warning (like account blockage) AND an external link to click. This is the #1 tactic used in cyber fraud to scare people into entering passwords, PINs, or bank details on a fake website.";
                  } else if (desc.includes("zero-day phishing infrastructure")) {
                    desc = "The website in this link was created less than 14 days ago. Fraudsters create brand new websites quickly to launch scam campaigns before security filters can detect them.";
                  }

                  return (
                    <div key={idx} className="p-4 bg-slate-50/90 hover:bg-slate-50 rounded-2xl border border-slate-200 transition-all space-y-2.5">
                      <div className="flex flex-wrap items-center justify-between gap-2 text-xs">
                        <span className="font-bold text-slate-900 text-sm">
                          {title}
                        </span>
                        <span className={`inline-flex items-center px-2.5 py-1 rounded-lg text-xs font-bold font-mono tracking-tight shadow-sm ${
                          isPositive 
                            ? 'bg-rose-100 text-rose-800 border border-rose-200' 
                            : 'bg-emerald-100 text-emerald-800 border border-emerald-200'
                        }`}>
                          {isPositive ? `+${weightVal.toFixed(1)} Threat Impact` : `-${weightVal.toFixed(1)} Safe Factor`}
                        </span>
                      </div>
                      
                      <div className="w-full bg-slate-200/80 rounded-full h-2 overflow-hidden">
                        <div
                          className={`h-full rounded-full transition-all duration-500 ${isPositive ? 'bg-rose-500' : 'bg-emerald-500'}`}
                          style={{ width: `${Math.min(100, (weightVal / 40) * 100)}%` }}
                        />
                      </div>

                      <p className="text-xs text-slate-600 leading-relaxed font-sans">
                        {desc}
                      </p>
                    </div>
                  );
                })
              ) : (
                <div className="p-5 bg-slate-50 rounded-2xl text-center text-xs text-slate-600 border border-slate-200">
                  ✅ <strong>Clean Scan:</strong> No anomalous threat signals detected in this message.
                </div>
              )}
            </div>
          </div>

          {/* Security Recommendations & Action Playbook */}
          {scan.security_recommendations && scan.security_recommendations.length > 0 && (
            <div className="bg-white rounded-3xl border border-slate-200 p-6 sm:p-8 shadow-card space-y-3">
              <h3 className="text-sm font-bold text-slate-900 font-heading flex items-center space-x-2">
                <CheckCircle2 className="w-4 h-4 text-emerald-600" />
                <span>Immediate Incident Remediation Playbook</span>
              </h3>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-3 pt-2">
                {scan.security_recommendations.map((rec, i) => (
                  <div key={i} className="flex items-start space-x-3 p-3.5 bg-slate-50 rounded-2xl border border-slate-200 text-xs">
                    <span className="w-5 h-5 rounded-full bg-blue-100 text-blue-700 flex items-center justify-center font-bold font-mono text-[10px] shrink-0">
                      {i + 1}
                    </span>
                    <span className="text-slate-700 font-medium">{rec}</span>
                  </div>
                ))}
              </div>
            </div>
          )}

        </div>
      )}

      {/* ─── 3. In-Context Ollama AI Q&A Panel ─── */}
      <div className="bg-white rounded-3xl border border-blue-200 shadow-card p-6 sm:p-8 space-y-4">
        <div className="flex items-center justify-between border-b border-slate-100 pb-4">
          <div className="flex items-center space-x-3">
            <div className="w-9 h-9 rounded-xl bg-blue-100 text-blue-600 flex items-center justify-center">
              <Bot className="w-5 h-5" />
            </div>
            <div>
              <h3 className="text-sm font-bold text-slate-900 font-heading flex items-center space-x-2">
                <span>Ask Ollama AI About This Scan</span>
                <span className="px-2 py-0.5 rounded-full text-[9px] font-mono font-bold bg-blue-50 text-blue-700 border border-blue-200">
                  Llama 3.1 Context Injected
                </span>
              </h3>
              <p className="text-xs text-slate-500">Ask why this was flagged, what precautions to take, or report advice.</p>
            </div>
          </div>
        </div>

        {/* Q&A Chat History */}
        {aiQaHistory.length > 0 && (
          <div className="space-y-3 max-h-80 overflow-y-auto pr-1">
            {aiQaHistory.map((item, idx) => (
              <div key={idx} className="space-y-2">
                <div className="p-3 bg-blue-50 rounded-xl rounded-tr-none text-xs text-blue-900 font-medium ml-auto max-w-[85%] border border-blue-200">
                  <span className="font-bold">Q:</span> {item.question}
                </div>
                <div className="p-4 bg-slate-50 rounded-xl rounded-tl-none text-xs text-slate-800 leading-relaxed max-w-[90%] border border-slate-200 whitespace-pre-wrap font-sans">
                  {item.answer}
                </div>
              </div>
            ))}
          </div>
        )}

        {/* Quick Sample Questions */}
        <div className="flex flex-wrap gap-2 pt-1">
          {quickQuestions.map((q, idx) => (
            <button
              key={idx}
              type="button"
              onClick={() => handleAskScanAi(q)}
              disabled={aiLoading}
              className="px-3 py-1 rounded-lg bg-slate-100 hover:bg-slate-200 border border-slate-200 text-[11px] font-semibold text-slate-700 transition-colors disabled:opacity-50"
            >
              "{q}"
            </button>
          ))}
        </div>

        {/* Input Form */}
        <div className="flex items-center space-x-2 pt-2">
          <input
            type="text"
            value={aiQuestion}
            onChange={(e) => setAiQuestion(e.target.value)}
            onKeyDown={(e) => { if (e.key === 'Enter') handleAskScanAi(); }}
            placeholder="Type your question about this specific scan..."
            className="flex-1 px-4 py-2.5 bg-slate-50 border border-slate-200 rounded-xl text-xs text-slate-900 placeholder-slate-400 focus:bg-white focus:border-blue-600 focus:outline-none"
          />
          <button
            type="button"
            onClick={() => handleAskScanAi()}
            disabled={!aiQuestion.trim() || aiLoading}
            className="px-4 py-2.5 bg-blue-600 hover:bg-blue-700 text-white rounded-xl text-xs font-bold flex items-center space-x-1.5 shadow-sm disabled:opacity-50"
          >
            {aiLoading ? <Loader2 className="w-3.5 h-3.5 animate-spin" /> : <Send className="w-3.5 h-3.5" />}
            <span>Ask</span>
          </button>
        </div>
      </div>

    </div>
  );
};
