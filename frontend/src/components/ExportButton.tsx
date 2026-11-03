import React, { useState } from 'react';
import { FileText, FileCode, Check, Copy } from 'lucide-react';
import { api } from '../services/api';

interface ExportButtonProps {
  scanId: string;
}

export const ExportButton: React.FC<ExportButtonProps> = ({ scanId }) => {
  const [downloading, setDownloading] = useState<'pdf' | 'json' | null>(null);
  const [downloaded, setDownloaded] = useState<'pdf' | 'json' | null>(null);
  const [copied, setCopied] = useState(false);

  const handleCopySummary = async () => {
    try {
      const details = await api.getScanDetails(scanId);
      const summaryText = 
`🛡️ ThreatScan AI - Threat Audit Report
--------------------------------------
Scan ID: ${details.id}
Channel: ${details.channel.toUpperCase()}
Verdict Tier: ${details.risk_tier.toUpperCase()} RISK (Score: ${details.risk_score}/100)
Category: ${details.detected_category}
Language: ${details.detected_language}
Links Analyzed: ${details.link_analysis ? details.link_analysis.length : 0}

Detected Triggers:
${details.suspicious_keywords ? details.suspicious_keywords.map(k => ` • "${k.keyword}" (${k.category})`).join('\n') : ' None'}

Security Recommendations:
${details.security_recommendations ? details.security_recommendations.map(r => ` • ${r}`).join('\n') : ' None'}

Reported via ThreatScan AI Engine`;

      await navigator.clipboard.writeText(summaryText);
      setCopied(true);
      setTimeout(() => setCopied(false), 2500);
    } catch (err) {
      console.error('Failed to copy summary:', err);
    }
  };

  const handleExport = async (format: 'pdf' | 'json') => {
    setDownloading(format);
    try {
      const blob = await api.exportScan(scanId, format);
      const url = window.URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', `threatscan_${scanId}.${format}`);
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      window.URL.revokeObjectURL(url);

      setDownloaded(format);
      setTimeout(() => setDownloaded(null), 3000);
    } catch (err: any) {
      console.error('Export download failed:', err);
      alert(err.message || 'Export download failed');
    } finally {
      setDownloading(null);
    }
  };

  return (
    <div className="flex flex-wrap items-center gap-2 font-mono text-xs">
      <button
        onClick={handleCopySummary}
        className="flex items-center space-x-1.5 px-3 py-2 bg-slate-100 hover:bg-slate-200 border border-slate-200 text-slate-700 rounded-xl transition-all shadow-sm active:scale-95"
      >
        {copied ? (
          <>
            <Check className="w-3.5 h-3.5 text-emerald-600" />
            <span className="text-emerald-700 font-bold">Copied Summary!</span>
          </>
        ) : (
          <>
            <Copy className="w-3.5 h-3.5 text-blue-600" />
            <span>Copy Summary</span>
          </>
        )}
      </button>

      <button
        onClick={() => handleExport('pdf')}
        disabled={downloading !== null}
        className="flex items-center space-x-1.5 px-3.5 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-xl transition-all shadow-md shadow-blue-600/20 disabled:opacity-50 active:scale-95 font-bold"
      >
        {downloaded === 'pdf' ? (
          <Check className="w-3.5 h-3.5 text-white" />
        ) : (
          <FileText className="w-3.5 h-3.5" />
        )}
        <span>{downloading === 'pdf' ? 'Generating PDF...' : downloaded === 'pdf' ? 'Downloaded PDF' : 'Export PDF Audit'}</span>
      </button>

      <button
        onClick={() => handleExport('json')}
        disabled={downloading !== null}
        className="flex items-center space-x-1.5 px-3 py-2 bg-slate-100 hover:bg-slate-200 border border-slate-200 text-slate-700 rounded-xl transition-all shadow-sm disabled:opacity-50 active:scale-95"
      >
        {downloaded === 'json' ? (
          <Check className="w-3.5 h-3.5 text-emerald-600" />
        ) : (
          <FileCode className="w-3.5 h-3.5 text-slate-500" />
        )}
        <span>{downloading === 'json' ? 'Downloading...' : 'JSON Evidence'}</span>
      </button>
    </div>
  );
};
