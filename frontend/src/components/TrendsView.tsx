import React, { useEffect, useState } from 'react';
import type { TrendPoint } from '../types/scan';
import { api } from '../services/api';
import { 
  ResponsiveContainer, 
  AreaChart, 
  Area, 
  XAxis, 
  YAxis, 
  Tooltip, 
  CartesianGrid, 
  BarChart, 
  Bar, 
  Legend 
} from 'recharts';
import { 
  BarChart3, 
  TrendingUp
} from 'lucide-react';

export const TrendsView: React.FC = () => {
  const [trends, setTrends] = useState<TrendPoint[]>([]);
  const [loading, setLoading] = useState<boolean>(true);

  useEffect(() => {
    api.getTrends()
      .then((data) => setTrends(data))
      .catch((err) => console.error(err))
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return (
      <div className="p-16 text-center text-xs font-mono text-blue-600 animate-pulse">
        Loading Threat Intelligence Trends Dashboard...
      </div>
    );
  }

  const totalScans = trends.reduce((acc, curr) => acc + curr.total, 0);
  const totalHigh = trends.reduce((acc, curr) => acc + curr.high, 0);
  const totalMedium = trends.reduce((acc, curr) => acc + curr.medium, 0);
  const totalLow = trends.reduce((acc, curr) => acc + curr.low, 0);

  return (
    <div className="space-y-8 max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 animate-in fade-in duration-300">
      
      {/* ─── Header Banner ─── */}
      <div className="bg-white border border-slate-200 rounded-3xl p-6 sm:p-8 shadow-card flex flex-col md:flex-row md:items-center justify-between gap-6">
        <div>
          <div className="flex items-center space-x-2 text-blue-600 font-mono text-xs font-bold uppercase mb-1">
            <TrendingUp className="w-4 h-4" />
            <span>Cyber Threat Intelligence Analytics</span>
          </div>
          <h2 className="text-2xl font-bold text-slate-900 font-heading">
            Threat Volume Timeline &amp; Risk Distribution
          </h2>
          <p className="text-xs text-slate-500 mt-1">
            7-Day longitudinal scan activity and risk tier metrics.
          </p>
        </div>

        {/* 4 Quick Stat Badges */}
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
          <div className="p-3 bg-slate-50 border border-slate-200 rounded-2xl text-center">
            <p className="text-[10px] text-slate-400 font-mono uppercase font-bold">Total Scans</p>
            <p className="text-xl font-extrabold text-slate-900 font-heading">{totalScans}</p>
          </div>
          <div className="p-3 bg-rose-50 border border-rose-200 rounded-2xl text-center">
            <p className="text-[10px] text-rose-600 font-mono uppercase font-bold">High Risk</p>
            <p className="text-xl font-extrabold text-rose-700 font-heading">{totalHigh}</p>
          </div>
          <div className="p-3 bg-amber-50 border border-amber-200 rounded-2xl text-center">
            <p className="text-[10px] text-amber-600 font-mono uppercase font-bold">Medium Risk</p>
            <p className="text-xl font-extrabold text-amber-700 font-heading">{totalMedium}</p>
          </div>
          <div className="p-3 bg-emerald-50 border border-emerald-200 rounded-2xl text-center">
            <p className="text-[10px] text-emerald-600 font-mono uppercase font-bold">Low Risk</p>
            <p className="text-xl font-extrabold text-emerald-700 font-heading">{totalLow}</p>
          </div>
        </div>
      </div>

      {/* ─── Recharts Area Chart ─── */}
      <div className="bg-white border border-slate-200 rounded-3xl p-6 sm:p-8 shadow-card">
        <div className="flex items-center justify-between mb-6">
          <div>
            <h3 className="text-base font-bold text-slate-900 font-heading flex items-center space-x-2">
              <BarChart3 className="w-4 h-4 text-blue-600" />
              <span>7-Day Threat Volume Ingestion Timeline</span>
            </h3>
            <p className="text-xs text-slate-500">Continuous classification stream over time</p>
          </div>
          <span className="px-2.5 py-1 bg-slate-100 text-slate-600 rounded-lg text-xs font-mono font-semibold">
            Aggregated Daily
          </span>
        </div>

        <div className="h-80 w-full">
          <ResponsiveContainer width="100%" height="100%">
            <AreaChart data={trends} margin={{ top: 10, right: 20, left: -20, bottom: 0 }}>
              <defs>
                <linearGradient id="colorHigh" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#DC2626" stopOpacity={0.3}/>
                  <stop offset="95%" stopColor="#DC2626" stopOpacity={0}/>
                </linearGradient>
                <linearGradient id="colorMedium" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#EA580C" stopOpacity={0.3}/>
                  <stop offset="95%" stopColor="#EA580C" stopOpacity={0}/>
                </linearGradient>
                <linearGradient id="colorLow" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#16A34A" stopOpacity={0.3}/>
                  <stop offset="95%" stopColor="#16A34A" stopOpacity={0}/>
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" stroke="#F1F5F9" />
              <XAxis dataKey="date" stroke="#94A3B8" fontSize={11} fontFamily="Inter" />
              <YAxis stroke="#94A3B8" fontSize={11} fontFamily="Inter" />
              <Tooltip
                contentStyle={{ backgroundColor: '#FFFFFF', borderColor: '#E2E8F0', borderRadius: '12px', boxShadow: '0 10px 25px -5px rgba(0, 0, 0, 0.1)', color: '#0F172A', fontSize: '12px' }}
              />
              <Area type="monotone" dataKey="high" stroke="#DC2626" strokeWidth={2} fillOpacity={1} fill="url(#colorHigh)" name="High Risk" />
              <Area type="monotone" dataKey="medium" stroke="#EA580C" strokeWidth={2} fillOpacity={1} fill="url(#colorMedium)" name="Medium Risk" />
              <Area type="monotone" dataKey="low" stroke="#16A34A" strokeWidth={2} fillOpacity={1} fill="url(#colorLow)" name="Low Risk" />
            </AreaChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* ─── Risk Level Distribution Bar Chart ─── */}
      <div className="bg-white border border-slate-200 rounded-3xl p-6 sm:p-8 shadow-card">
        <h3 className="text-base font-bold text-slate-900 font-heading mb-6">
          Daily Risk Tier Volume Comparison
        </h3>

        <div className="h-72 w-full">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={trends}>
              <CartesianGrid strokeDasharray="3 3" stroke="#F1F5F9" />
              <XAxis dataKey="date" stroke="#94A3B8" fontSize={11} fontFamily="Inter" />
              <YAxis stroke="#94A3B8" fontSize={11} fontFamily="Inter" />
              <Tooltip contentStyle={{ backgroundColor: '#FFFFFF', borderColor: '#E2E8F0', borderRadius: '12px', fontSize: '12px' }} />
              <Legend wrapperStyle={{ fontSize: '12px', fontFamily: 'Inter', color: '#0F172A' }} />
              <Bar dataKey="low" fill="#16A34A" name="Low Risk (Clean)" radius={[6, 6, 0, 0]} />
              <Bar dataKey="medium" fill="#EA580C" name="Medium Risk" radius={[6, 6, 0, 0]} />
              <Bar dataKey="high" fill="#DC2626" name="High Risk (Phishing)" radius={[6, 6, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

    </div>
  );
};
