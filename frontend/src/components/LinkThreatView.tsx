import React from 'react';
import type { LinkThreat } from '../types/scan';
import { ExternalLink, Globe } from 'lucide-react';

interface LinkThreatViewProps {
  links: LinkThreat[];
}

export const LinkThreatView: React.FC<LinkThreatViewProps> = ({ links }) => {
  if (!links || links.length === 0) {
    return (
      <div className="p-6 text-center text-xs text-slate-500 font-mono">
        No hyperlinks extracted from this payload.
      </div>
    );
  }

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between border-b border-slate-100 pb-3">
        <div className="flex items-center space-x-2">
          <Globe className="w-4 h-4 text-blue-600" />
          <h3 className="text-sm font-bold text-slate-900 font-heading">
            Zero-Day Deep Link &amp; Domain Analysis ({links.length} Extracted)
          </h3>
        </div>
        <span className="text-[11px] font-mono text-slate-400">Entropy &amp; RDAP Intelligence</span>
      </div>

      <div className="space-y-3">
        {links.map((link, idx) => {
          const isHigh = link.entropy > 3.8 || link.suspicious_tld || link.mismatch;
          const badgeColor = isHigh ? 'bg-rose-50 text-rose-700 border-rose-200' : 'bg-emerald-50 text-emerald-700 border-emerald-200';

          return (
            <div key={idx} className="p-4 bg-slate-50 rounded-2xl border border-slate-200 space-y-3">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div className="flex items-center space-x-2 max-w-md truncate">
                  <ExternalLink className="w-3.5 h-3.5 text-slate-400 shrink-0" />
                  <span className="font-mono text-xs font-bold text-slate-900 truncate" title={link.url}>
                    {link.url}
                  </span>
                </div>
                <div className="flex items-center space-x-2">
                  <span className={`px-2 py-0.5 rounded text-[10px] font-mono font-bold border ${badgeColor}`}>
                    {link.risk_contribution || (isHigh ? 'High Risk Signal' : 'Clean Signal')}
                  </span>
                  <span className="text-[10px] font-mono uppercase px-2 py-0.5 rounded bg-white text-slate-600 border border-slate-200">
                    {link.domain}
                  </span>
                </div>
              </div>

              {/* Forensics Grid */}
              <div className="grid grid-cols-2 sm:grid-cols-4 gap-2 text-xs font-mono">
                <div className="p-2.5 bg-white rounded-xl border border-slate-200">
                  <span className="text-[10px] text-slate-400 block">Shannon Entropy</span>
                  <span className="font-bold text-slate-900">
                    {link.entropy !== undefined ? `${link.entropy.toFixed(2)}` : 'N/A'}
                  </span>
                  <span className="text-[9px] text-slate-500 block">
                    {link.entropy && link.entropy > 3.8 ? '⚠️ High Randomness' : 'Normal'}
                  </span>
                </div>

                <div className="p-2.5 bg-white rounded-xl border border-slate-200">
                  <div className="flex items-center justify-between mb-0.5">
                    <span className="text-[10px] text-slate-400">Domain Age</span>
                    {link.domain_age_verified
                      ? <span className="text-[8px] font-bold text-emerald-600 bg-emerald-50 border border-emerald-200 px-1 py-0.5 rounded-full">● Live RDAP</span>
                      : <span className="text-[8px] font-bold text-amber-600 bg-amber-50 border border-amber-200 px-1 py-0.5 rounded-full">~ Est.</span>
                    }
                  </div>
                  <span className="font-bold text-slate-900 font-mono">
                    {link.domain_age_days
                      ? `${link.domain_age_verified ? '' : '~'}${link.domain_age_days} days`
                      : '< 14 days (Zero-Day)'}
                  </span>
                  <span className="text-[9px] text-slate-500 block">
                    {link.domain_age_days && link.domain_age_days < 30 ? '⚠️ Newly Registered' : 'Established'}
                  </span>
                </div>

                <div className="p-2.5 bg-white rounded-xl border border-slate-200">
                  <span className="text-[10px] text-slate-400 block">Suspicious TLD</span>
                  <span className="font-bold text-slate-900">
                    {link.suspicious_tld ? 'Yes (.top/.xyz/.icu)' : 'No (Standard)'}
                  </span>
                </div>

                <div className="p-2.5 bg-white rounded-xl border border-slate-200">
                  <span className="text-[10px] text-slate-400 block">Brand Mismatch</span>
                  <span className="font-bold text-slate-900">
                    {link.mismatch ? '⚠️ Spoof Detected' : 'Aligned'}
                  </span>
                </div>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};
