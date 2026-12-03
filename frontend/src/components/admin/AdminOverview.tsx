import React from 'react';
import { motion } from 'framer-motion';
import { Bar, BarChart, CartesianGrid, Cell, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { Activity, ArrowRight, Mail, MessageSquare, QrCode, ScanLine, ShieldAlert, Users } from 'lucide-react';
import type { AdminOverviewStats, AdminRecentScan } from '../../types/scan';
import { formatDateTime } from '../../lib/ui';
import { stagger } from '../../lib/motion';
import { StatCard, ChartCard } from '../ui/Cards';
import { DataTable, type Column } from '../ui/DataTable';
import { ChannelBadge, RiskBadge } from '../ui/Badges';
import { ChartTooltip } from '../ui/ChartTooltip';
import { chartAxis, chartGrid } from '../../lib/ui';
import { Button } from '../ui/Button';
import { EmptyState } from '../ui/States';
import { UserAvatar } from './UserAvatar';

interface AdminOverviewProps {
  overview: AdminOverviewStats | null;
  loading: boolean;
  onOpenUsers: () => void;
  onInvestigate: (userId: string) => void;
}

export const AdminOverview: React.FC<AdminOverviewProps> = ({ overview, loading, onOpenUsers, onInvestigate }) => {
  const channelMix = overview
    ? [
        { name: 'Email', value: overview.email_scans, color: '#7DD3FC' },
        { name: 'SMS / WhatsApp', value: overview.message_scans, color: '#34D399' },
        { name: 'QR', value: overview.qr_scans, color: '#C4B5FD' },
      ]
    : [];
  const highShare = overview?.total_scans ? (overview.high_risk_scans / overview.total_scans) * 100 : 0;

  const columns: Column<AdminRecentScan>[] = [
    { key: 'user', header: 'User', hideOnMobile: true, render: (s) => (
      <div className="flex items-center gap-2.5">
        <UserAvatar name={s.user_name} />
        <div className="min-w-0">
          <p className="truncate font-medium text-slate-100">{s.user_name}</p>
          <p className="truncate font-mono text-[11px] text-slate-500">{s.user_email}</p>
        </div>
      </div>
    ) },
    { key: 'channel', header: 'Channel', render: (s) => <ChannelBadge channel={s.channel} /> },
    { key: 'category', header: 'Category', render: (s) => <span className="text-slate-200">{s.detected_category}</span> },
    { key: 'risk', header: 'Risk', render: (s) => <RiskBadge tier={s.risk_tier} score={s.risk_score} /> },
    { key: 'date', header: 'When', render: (s) => <span className="whitespace-nowrap font-mono text-xs text-slate-400">{formatDateTime(s.created_at)}</span> },
    { key: 'act', header: '', align: 'right', render: (s) => <Button variant="outline" size="sm" onClick={(e) => { e.stopPropagation(); onInvestigate(s.user_id); }}>Investigate</Button> },
  ];

  return (
    <motion.div variants={stagger} initial="hidden" animate="show" className="space-y-6">
      <motion.div variants={stagger} className="grid grid-cols-2 gap-4 lg:grid-cols-3 2xl:grid-cols-6">
        <StatCard label="Total users" value={overview?.total_users ?? null} loading={loading && !overview} icon={Users} tone="violet" hint="Open directory →" onClick={onOpenUsers} />
        <StatCard label="Total scans" value={overview?.total_scans ?? null} loading={loading && !overview} icon={ScanLine} tone="sky" hint="Platform-wide" />
        <StatCard label="Email scans" value={overview?.email_scans ?? null} loading={loading && !overview} icon={Mail} tone="sky" hint="Phishing analysis" />
        <StatCard label="Message scans" value={overview?.message_scans ?? null} loading={loading && !overview} icon={MessageSquare} tone="emerald" hint="SMS & WhatsApp" />
        <StatCard label="QR scans" value={overview?.qr_scans ?? null} loading={loading && !overview} icon={QrCode} tone="violet" hint="Quishing forensics" />
        <StatCard label="High-risk" value={overview?.high_risk_scans ?? null} loading={loading && !overview} icon={ShieldAlert} tone="rose" hint={overview ? `${highShare.toFixed(1)}% of all scans` : 'Critical & high'} />
      </motion.div>

      <div className="grid gap-6 xl:grid-cols-3">
        <ChartCard title="Channel mix" description="Where scanned payloads arrived from" icon={Activity}>
          {overview?.total_scans ? (
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={channelMix} margin={{ top: 8, right: 8, left: -24, bottom: 0 }}>
                  <CartesianGrid {...chartGrid} />
                  <XAxis dataKey="name" {...chartAxis} />
                  <YAxis {...chartAxis} allowDecimals={false} />
                  <Tooltip content={<ChartTooltip />} cursor={{ fill: 'rgba(148,163,184,0.06)' }} />
                  <Bar dataKey="value" name="Scans" radius={[8, 8, 0, 0]} maxBarSize={56}>
                    {channelMix.map((c) => <Cell key={c.name} fill={c.color} />)}
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            </div>
          ) : (
            <EmptyState icon={Activity} title="No scans recorded" className="h-64" />
          )}
        </ChartCard>

        <ChartCard
          title="Recent platform activity"
          description="Latest analyses across all users"
          icon={ScanLine}
          className="xl:col-span-2"
          action={<Button variant="ghost" size="sm" iconRight={ArrowRight} onClick={onOpenUsers}>All users</Button>}
        >
          <DataTable
            rows={overview?.recent_activity ?? []}
            columns={columns}
            rowKey={(s) => s.id}
            onRowClick={(s) => onInvestigate(s.user_id)}
            mobileTitle={(s) => (
              <div className="flex items-center gap-2.5">
                <UserAvatar name={s.user_name} />
                <div className="min-w-0"><p className="truncate font-medium text-slate-100">{s.user_name}</p><p className="truncate font-mono text-[11px] text-slate-500">{s.user_email}</p></div>
              </div>
            )}
            empty={<EmptyState icon={ScanLine} title={loading ? 'Loading activity…' : 'No recent activity'} />}
          />
        </ChartCard>
      </div>
    </motion.div>
  );
};
