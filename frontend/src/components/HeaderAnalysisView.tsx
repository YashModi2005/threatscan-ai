import React from 'react';
import type { HeaderAnalysis } from '../types/scan';
import { Mail, CheckCircle2, XCircle, AlertTriangle } from 'lucide-react';

interface HeaderAnalysisViewProps {
  analysis: HeaderAnalysis;
}

export const HeaderAnalysisView: React.FC<HeaderAnalysisViewProps> = ({ analysis }) => {
  if (!analysis) return null;

  const isSpfPass = analysis.spf_status?.toLowerCase().includes('pass');
  const isDmarcPass = analysis.dmarc_status?.toLowerCase().includes('pass');
  const hasMismatches = analysis.mismatches && analysis.mismatches.length > 0;

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between border-b border-slate-100 pb-3">
        <div className="flex items-center space-x-2">
          <Mail className="w-4 h-4 text-blue-600" />
          <h3 className="text-sm font-bold text-slate-900 font-heading">
            MIME Email Authentication &amp; Header Cryptography
          </h3>
        </div>
        <span className="text-[11px] font-mono text-slate-400">SPF / DMARC / Return-Path</span>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-3 font-mono text-xs">
        {/* SPF Status */}
        <div className="p-3.5 bg-slate-50 rounded-2xl border border-slate-200 space-y-1">
          <span className="text-[10px] text-slate-400 uppercase">SPF Authentication</span>
          <div className="flex items-center space-x-1.5">
            {isSpfPass ? (
              <>
                <CheckCircle2 className="w-4 h-4 text-emerald-600" />
                <span className="font-bold text-emerald-700">{analysis.spf_status || 'PASS'}</span>
              </>
            ) : (
              <>
                <XCircle className="w-4 h-4 text-rose-600" />
                <span className="font-bold text-rose-700">{analysis.spf_status || 'FAIL / SOFTFAIL'}</span>
              </>
            )}
          </div>
        </div>

        {/* DMARC Status */}
        <div className="p-3.5 bg-slate-50 rounded-2xl border border-slate-200 space-y-1">
          <span className="text-[10px] text-slate-400 uppercase">DMARC Status</span>
          <div className="flex items-center space-x-1.5">
            {isDmarcPass ? (
              <>
                <CheckCircle2 className="w-4 h-4 text-emerald-600" />
                <span className="font-bold text-emerald-700">{analysis.dmarc_status || 'PASS'}</span>
              </>
            ) : (
              <>
                <AlertTriangle className="w-4 h-4 text-amber-600" />
                <span className="font-bold text-amber-700">{analysis.dmarc_status || 'MISSING / NONE'}</span>
              </>
            )}
          </div>
        </div>

        {/* Mismatches */}
        <div className="p-3.5 bg-slate-50 rounded-2xl border border-slate-200 space-y-1">
          <span className="text-[10px] text-slate-400 uppercase">Sender Display Spoofing</span>
          <div className="flex items-center space-x-1.5">
            {hasMismatches ? (
              <>
                <XCircle className="w-4 h-4 text-rose-600" />
                <span className="font-bold text-rose-700">MISMATCH DETECTED</span>
              </>
            ) : (
              <>
                <CheckCircle2 className="w-4 h-4 text-emerald-600" />
                <span className="font-bold text-emerald-700">NAME ALIGNED</span>
              </>
            )}
          </div>
        </div>
      </div>

      <div className="p-4 bg-slate-50 rounded-2xl border border-slate-200 text-xs font-mono space-y-2">
        <div className="flex items-center justify-between">
          <span className="text-slate-500">From Header:</span>
          <span className="font-bold text-slate-900">{analysis.from_header || 'N/A'}</span>
        </div>
        <div className="flex items-center justify-between">
          <span className="text-slate-500">Reply-To Header:</span>
          <span className="font-bold text-slate-900">{analysis.reply_to || 'Aligned with From'}</span>
        </div>
        <div className="flex items-center justify-between">
          <span className="text-slate-500">Return-Path:</span>
          <span className="font-bold text-slate-900">{analysis.return_path || 'N/A'}</span>
        </div>
        <div className="flex items-center justify-between">
          <span className="text-slate-500">Received Hops:</span>
          <span className="font-bold text-slate-900">{analysis.received_hops} Relay Hops</span>
        </div>
      </div>
    </div>
  );
};
