import React, { useState } from 'react';
import { Check, Copy, FileCode, FileText } from 'lucide-react';
import { api } from '../services/api';
import { errorMessage } from '../lib/ui';
import { Button } from './ui/Button';

interface ExportButtonProps {
  scanId: string;
  onError?: (message: string) => void;
}

export const ExportButton: React.FC<ExportButtonProps> = ({ scanId, onError }) => {
  const [downloading, setDownloading] = useState<'pdf' | 'json' | null>(null);
  const [downloaded, setDownloaded] = useState<'pdf' | 'json' | null>(null);
  const [copied, setCopied] = useState(false);
  const [copying, setCopying] = useState(false);

  const handleCopySummary = async () => {
    setCopying(true);
    try {
      const details = await api.getScanDetails(scanId);
      const summaryText =
`ThreatScan AI - Threat Audit Report
--------------------------------------
Scan ID: ${details.id}
Channel: ${details.channel.toUpperCase()}
Verdict Tier: ${details.risk_tier.toUpperCase()} RISK (Score: ${details.risk_score}/100)
Category: ${details.detected_category}
Language: ${details.detected_language}
Links Analyzed: ${details.link_analysis ? details.link_analysis.length : 0}

Detected Triggers:
${details.suspicious_keywords?.length ? details.suspicious_keywords.map(k => ` • "${k.keyword}" (${k.category})`).join('\n') : ' None'}

Security Recommendations:
${details.security_recommendations?.length ? details.security_recommendations.map(r => ` • ${r}`).join('\n') : ' None'}

Reported via ThreatScan AI Engine`;
      await navigator.clipboard.writeText(summaryText);
      setCopied(true);
      setTimeout(() => setCopied(false), 2500);
    } catch (err) {
      onError?.(errorMessage(err, 'Could not copy the summary.'));
    } finally {
      setCopying(false);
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
    } catch (err) {
      onError?.(errorMessage(err, 'Export download failed'));
    } finally {
      setDownloading(null);
    }
  };

  return (
    <div className="flex flex-wrap items-center gap-2">
      <Button variant="secondary" size="sm" icon={copied ? Check : Copy} loading={copying} onClick={handleCopySummary}>
        {copied ? 'Copied' : 'Copy summary'}
      </Button>
      <Button variant="secondary" size="sm" icon={downloaded === 'json' ? Check : FileCode} loading={downloading === 'json'} disabled={downloading !== null} onClick={() => handleExport('json')}>
        JSON
      </Button>
      <Button size="sm" icon={downloaded === 'pdf' ? Check : FileText} loading={downloading === 'pdf'} disabled={downloading !== null} onClick={() => handleExport('pdf')}>
        {downloading === 'pdf' ? 'Generating…' : downloaded === 'pdf' ? 'Downloaded' : 'Export PDF'}
      </Button>
    </div>
  );
};
