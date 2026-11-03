import React, { useState } from 'react';
import type { ScanSummaryItem, ChannelType, RiskTier } from '../types/scan';
import { 
  History, 
  Search, 
  Mail, 
  MessageSquare, 
  PhoneCall, 
  QrCode, 
  Trash2 
} from 'lucide-react';

interface ScanHistoryViewProps {
  scans: ScanSummaryItem[];
  onSelectScan: (scanId: string) => void;
  onDeleteScan?: (scanId: string) => void;
  onNewScan: () => void;
}

export const ScanHistoryView: React.FC<ScanHistoryViewProps> = ({
  scans,
  onSelectScan,
  onDeleteScan,
  onNewScan
}) => {
  const [searchQuery, setSearchQuery] = useState('');
  const [tierFilter, setTierFilter] = useState<'All' | 'Critical' | 'High' | 'Medium' | 'Low'>('All');
  const [channelFilter, setChannelFilter] = useState<'All' | ChannelType>('All');
  const [currentPage, setCurrentPage] = useState(1);
  const itemsPerPage = 10;

  const getChannelIcon = (channel: ChannelType) => {
    switch (channel) {
      case 'email': return <Mail className="w-4 h-4 text-blue-600" />;
      case 'sms': return <MessageSquare className="w-4 h-4 text-cyan-600" />;
      case 'whatsapp': return <PhoneCall className="w-4 h-4 text-emerald-600" />;
      case 'qr': return <QrCode className="w-4 h-4 text-amber-600" />;
    }
  };

  const getTierBadge = (tier: RiskTier) => {
    switch (tier) {
      case 'Critical':
        return 'bg-rose-50 text-rose-700 border-rose-200';
      case 'High':
        return 'bg-orange-50 text-orange-700 border-orange-200';
      case 'Medium':
        return 'bg-amber-50 text-amber-700 border-amber-200';
      case 'Low':
      default:
        return 'bg-emerald-50 text-emerald-700 border-emerald-200';
    }
  };

  const filteredScans = scans.filter((s) => {
    const matchesSearch =
      s.detected_category.toLowerCase().includes(searchQuery.toLowerCase()) ||
      s.channel.toLowerCase().includes(searchQuery.toLowerCase()) ||
      s.id.toLowerCase().includes(searchQuery.toLowerCase());
    const matchesTier = tierFilter === 'All' || s.risk_tier === tierFilter;
    const matchesChannel = channelFilter === 'All' || s.channel === channelFilter;
    return matchesSearch && matchesTier && matchesChannel;
  });

  const totalPages = Math.ceil(filteredScans.length / itemsPerPage) || 1;
  const paginatedScans = filteredScans.slice((currentPage - 1) * itemsPerPage, currentPage * itemsPerPage);

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-6 animate-in fade-in duration-300">
      
      {/* ─── Header & Search Banner ─── */}
      <div className="bg-white rounded-3xl border border-slate-200 p-6 sm:p-8 shadow-card flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <div className="flex items-center space-x-2 text-blue-600 font-mono text-xs font-bold uppercase mb-1">
            <History className="w-4 h-4" />
            <span>Forensic Audit Ledger</span>
          </div>
          <h2 className="text-2xl font-bold text-slate-900 font-heading">
            Scan History &amp; Threat Records
          </h2>
          <p className="text-xs text-slate-500 mt-1">
            Chronological audit log of all multi-channel scans stored in the local SQLite database.
          </p>
        </div>

        <button
          onClick={onNewScan}
          className="inline-flex items-center space-x-2 px-5 py-3 rounded-xl bg-blue-600 hover:bg-blue-700 text-white font-bold text-xs shadow-md shadow-blue-600/20 transition-all self-start md:self-auto active:scale-95"
        >
          <span>+ Perform New Scan</span>
        </button>
      </div>

      {/* ─── Filter Bar ─── */}
      <div className="bg-white rounded-2xl border border-slate-200 p-4 shadow-sm flex flex-col md:flex-row items-center justify-between gap-4">
        
        {/* Search Input */}
        <div className="relative w-full md:w-80">
          <Search className="w-4 h-4 absolute left-3.5 top-3 text-slate-400" />
          <input
            type="text"
            value={searchQuery}
            onChange={(e) => {
              setSearchQuery(e.target.value);
              setCurrentPage(1);
            }}
            placeholder="Search by category, ID or channel..."
            className="w-full pl-9 pr-4 py-2 bg-slate-50 border border-slate-200 rounded-xl text-xs text-slate-900 placeholder-slate-400 focus:bg-white focus:border-blue-600 focus:outline-none"
          />
        </div>

        {/* Filter Chips */}
        <div className="flex flex-wrap items-center gap-2 w-full md:w-auto">
          {/* Tier Filter */}
          <div className="flex items-center space-x-1 bg-slate-100 p-1 rounded-xl border border-slate-200 text-xs">
            {(['All', 'Critical', 'High', 'Medium', 'Low'] as const).map((tier) => (
              <button
                key={tier}
                onClick={() => {
                  setTierFilter(tier);
                  setCurrentPage(1);
                }}
                className={`px-3 py-1 rounded-lg font-semibold transition-all ${
                  tierFilter === tier
                    ? 'bg-white text-blue-600 shadow-sm'
                    : 'text-slate-600 hover:text-slate-900'
                }`}
              >
                {tier}
              </button>
            ))}
          </div>

          {/* Channel Filter */}
          <div className="flex items-center space-x-1 bg-slate-100 p-1 rounded-xl border border-slate-200 text-xs">
            {(['All', 'email', 'sms', 'whatsapp', 'qr'] as const).map((ch) => (
              <button
                key={ch}
                onClick={() => {
                  setChannelFilter(ch);
                  setCurrentPage(1);
                }}
                className={`px-2.5 py-1 rounded-lg font-semibold uppercase font-mono transition-all text-[11px] ${
                  channelFilter === ch
                    ? 'bg-white text-blue-600 shadow-sm font-bold'
                    : 'text-slate-600 hover:text-slate-900'
                }`}
              >
                {ch}
              </button>
            ))}
          </div>
        </div>

      </div>

      {/* ─── Modern Full-Width Audit Table ─── */}
      <div className="bg-white rounded-3xl border border-slate-200 shadow-card overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="bg-slate-50 border-b border-slate-200 text-slate-500 font-mono text-[11px] uppercase tracking-wider">
              <tr>
                <th className="py-3.5 px-6 font-semibold">Scan ID</th>
                <th className="py-3.5 px-6 font-semibold">Channel</th>
                <th className="py-3.5 px-6 font-semibold">Scam Intent Category</th>
                <th className="py-3.5 px-6 font-semibold">Risk Verdict</th>
                <th className="py-3.5 px-6 font-semibold">ML Score</th>
                <th className="py-3.5 px-6 font-semibold">Timestamp</th>
                <th className="py-3.5 px-6 font-semibold text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 font-sans">
              {paginatedScans.length === 0 ? (
                <tr>
                  <td colSpan={7} className="py-12 text-center text-slate-400 font-mono text-xs">
                    No matching threat records found for current filter criteria.
                  </td>
                </tr>
              ) : (
                paginatedScans.map((scan) => (
                  <tr
                    key={scan.id}
                    onClick={() => onSelectScan(scan.id)}
                    className="hover:bg-slate-50/80 cursor-pointer transition-colors group"
                  >
                    <td className="py-4 px-6 font-mono text-slate-700 font-bold group-hover:text-blue-600 transition-colors">
                      {scan.id}
                    </td>

                    <td className="py-4 px-6">
                      <div className="flex items-center space-x-2">
                        <div className="w-7 h-7 rounded-lg bg-slate-100 flex items-center justify-center border border-slate-200">
                          {getChannelIcon(scan.channel)}
                        </div>
                        <span className="font-mono uppercase font-bold text-slate-700 text-[11px]">
                          {scan.channel}
                        </span>
                      </div>
                    </td>

                    <td className="py-4 px-6 font-semibold text-slate-900 max-w-[240px] truncate">
                      {scan.detected_category}
                    </td>

                    <td className="py-4 px-6">
                      <span className={`inline-block px-2.5 py-0.5 rounded-full text-[11px] font-bold border ${getTierBadge(scan.risk_tier)}`}>
                        {scan.risk_tier}
                      </span>
                    </td>

                    <td className="py-4 px-6 font-mono font-bold text-slate-900">
                      <span className={`text-sm ${
                        scan.risk_score >= 70 ? 'text-rose-600' : scan.risk_score >= 40 ? 'text-amber-600' : 'text-emerald-600'
                      }`}>
                        {Math.round(scan.risk_score)}
                      </span>
                      <span className="text-slate-400 text-[10px]">/100</span>
                    </td>

                    <td className="py-4 px-6 text-slate-500 font-mono text-[11px]">
                      {scan.created_at ? new Date(scan.created_at).toLocaleDateString() : 'Recent'}
                    </td>

                    <td className="py-4 px-6 text-right">
                      <div className="flex items-center justify-end space-x-2" onClick={(e) => e.stopPropagation()}>
                        <button
                          onClick={() => onSelectScan(scan.id)}
                          className="px-3 py-1 bg-blue-50 hover:bg-blue-100 text-blue-700 rounded-lg text-xs font-bold transition-colors"
                        >
                          View Report
                        </button>
                        {onDeleteScan && (
                          <button
                            onClick={() => {
                              if (confirm(`Delete scan record ${scan.id}?`)) {
                                onDeleteScan(scan.id);
                              }
                            }}
                            className="p-1.5 text-slate-400 hover:text-rose-600 hover:bg-rose-50 rounded-lg transition-colors"
                            title="Delete Record"
                          >
                            <Trash2 className="w-4 h-4" />
                          </button>
                        )}
                      </div>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>

        {/* Pagination Footer */}
        <div className="p-4 bg-slate-50 border-t border-slate-200 flex items-center justify-between text-xs text-slate-500 font-mono">
          <span>Showing {paginatedScans.length} of {filteredScans.length} total records</span>
          <div className="flex items-center space-x-2">
            <button
              onClick={() => setCurrentPage(p => Math.max(1, p - 1))}
              disabled={currentPage === 1}
              className="px-3 py-1 bg-white border border-slate-200 rounded-lg disabled:opacity-50 hover:bg-slate-100"
            >
              Previous
            </button>
            <span className="font-bold text-slate-700">Page {currentPage} of {totalPages}</span>
            <button
              onClick={() => setCurrentPage(p => Math.min(totalPages, p + 1))}
              disabled={currentPage === totalPages}
              className="px-3 py-1 bg-white border border-slate-200 rounded-lg disabled:opacity-50 hover:bg-slate-100"
            >
              Next
            </button>
          </div>
        </div>
      </div>

    </div>
  );
};
