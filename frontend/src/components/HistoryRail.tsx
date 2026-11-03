import React, { useState } from 'react';
import type { ScanSummaryItem, ChannelType, RiskTier } from '../types/scan';
import { Mail, MessageSquare, PhoneCall, QrCode, Clock, ChevronRight, Search, Trash2, Plus } from 'lucide-react';

interface HistoryRailProps {
  scans: ScanSummaryItem[];
  activeScanId: string | null;
  onSelectScan: (id: string) => void;
  onNewScan: () => void;
  onDeleteScan?: (id: string) => void;
}

export const HistoryRail: React.FC<HistoryRailProps> = ({
  scans,
  activeScanId,
  onSelectScan,
  onNewScan,
  onDeleteScan
}) => {
  const [searchQuery, setSearchQuery] = useState('');
  const [tierFilter, setTierFilter] = useState<'All' | 'Critical' | 'High' | 'Medium' | 'Low'>('All');

  const getChannelIcon = (channel: ChannelType) => {
    switch (channel) {
      case 'email': return <Mail className="w-3.5 h-3.5 text-blue-600" />;
      case 'sms': return <MessageSquare className="w-3.5 h-3.5 text-cyan-600" />;
      case 'whatsapp': return <PhoneCall className="w-3.5 h-3.5 text-emerald-600" />;
      case 'qr': return <QrCode className="w-3.5 h-3.5 text-amber-600" />;
    }
  };

  const getRiskBadge = (tier: RiskTier) => {
    switch (tier) {
      case 'Critical': return 'bg-rose-50 text-rose-700 border-rose-200';
      case 'High': return 'bg-orange-50 text-orange-700 border-orange-200';
      case 'Medium': return 'bg-amber-50 text-amber-700 border-amber-200';
      case 'Low':
      default: return 'bg-emerald-50 text-emerald-700 border-emerald-200';
    }
  };

  const filteredScans = scans.filter(s => {
    const matchesSearch = s.detected_category.toLowerCase().includes(searchQuery.toLowerCase()) ||
                          s.channel.toLowerCase().includes(searchQuery.toLowerCase()) ||
                          s.id.toLowerCase().includes(searchQuery.toLowerCase());
    const matchesTier = tierFilter === 'All' || s.risk_tier === tierFilter;
    return matchesSearch && matchesTier;
  });

  return (
    <aside className="w-80 bg-white border-r border-slate-200 flex flex-col h-[calc(100vh-4.5rem)] sticky top-18 shadow-sm">
      {/* Header */}
      <div className="p-4 border-b border-slate-200 space-y-3 bg-slate-50/50">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-2">
            <Clock className="w-4 h-4 text-slate-500" />
            <h3 className="text-xs font-bold text-slate-800 uppercase tracking-wider font-heading">Recent Scans</h3>
          </div>
          <button
            onClick={onNewScan}
            className="inline-flex items-center space-x-1 px-2.5 py-1 bg-blue-50 hover:bg-blue-100 border border-blue-200 text-blue-700 text-xs font-bold rounded-lg transition-colors"
          >
            <Plus className="w-3 h-3" />
            <span>New Scan</span>
          </button>
        </div>

        {/* Search & Filter Bar */}
        <div className="space-y-2">
          <div className="relative">
            <Search className="w-3.5 h-3.5 absolute left-2.5 top-2.5 text-slate-400" />
            <input
              type="text"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              placeholder="Search history..."
              className="w-full pl-8 pr-3 py-1.5 bg-white border border-slate-200 rounded-lg text-xs text-slate-900 placeholder-slate-400 focus:border-blue-600 focus:outline-none"
            />
          </div>

          <div className="flex items-center space-x-1 text-[10px] font-mono overflow-x-auto pb-1">
            {(['All', 'Critical', 'High', 'Medium', 'Low'] as const).map(tier => (
              <button
                key={tier}
                onClick={() => setTierFilter(tier)}
                className={`px-2 py-0.5 rounded-md transition-colors shrink-0 ${
                  tierFilter === tier
                    ? 'bg-blue-600 text-white font-bold'
                    : 'bg-white text-slate-600 hover:text-slate-900 border border-slate-200'
                }`}
              >
                {tier}
              </button>
            ))}
          </div>
        </div>
      </div>

      {/* Scans List */}
      <div className="flex-1 overflow-y-auto p-3 space-y-2">
        {filteredScans.length === 0 ? (
          <div className="text-center py-12 px-4">
            <p className="text-xs text-slate-500 mb-1 font-mono">No matching scans</p>
            <p className="text-[11px] text-slate-400">Try adjusting your search criteria.</p>
          </div>
        ) : (
          filteredScans.map((scan) => {
            const isSelected = activeScanId === scan.id;
            return (
              <div
                key={scan.id}
                onClick={() => onSelectScan(scan.id)}
                className={`group p-3 rounded-xl cursor-pointer transition-all border relative ${
                  isSelected
                    ? 'bg-blue-50/70 border-blue-500 shadow-sm ring-1 ring-blue-500/20'
                    : 'bg-white hover:bg-slate-50 border-slate-200'
                }`}
              >
                <div className="flex items-center justify-between mb-1">
                  <div className="flex items-center space-x-1.5">
                    {getChannelIcon(scan.channel)}
                    <span className="text-[11px] font-mono text-slate-700 uppercase font-bold">{scan.channel}</span>
                  </div>
                  <div className="flex items-center space-x-1">
                    <span className={`text-[10px] font-mono px-2 py-0.5 rounded-full border font-semibold ${getRiskBadge(scan.risk_tier)}`}>
                      {scan.risk_tier} ({Math.round(scan.risk_score)})
                    </span>
                    {onDeleteScan && (
                      <button
                        type="button"
                        onClick={(e) => {
                          e.stopPropagation();
                          if (confirm('Delete this scan from history?')) {
                            onDeleteScan(scan.id);
                          }
                        }}
                        className="p-1 text-slate-400 hover:text-rose-600 transition-colors opacity-0 group-hover:opacity-100"
                        title="Delete scan"
                      >
                        <Trash2 className="w-3 h-3" />
                      </button>
                    )}
                  </div>
                </div>
                
                <p className="text-xs text-slate-900 font-semibold truncate mb-1 font-sans">{scan.detected_category}</p>
                
                <div className="flex items-center justify-between text-[10px] text-slate-400 font-mono">
                  <span>{scan.id}</span>
                  <ChevronRight className="w-3 h-3 text-slate-400 group-hover:text-blue-600 transition-colors" />
                </div>
              </div>
            );
          })
        )}
      </div>
    </aside>
  );
};
