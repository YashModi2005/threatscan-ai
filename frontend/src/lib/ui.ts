import { clsx, type ClassValue } from 'clsx';
import { twMerge } from 'tailwind-merge';
import { Mail, MessageSquare, MessageCircle, QrCode, type LucideIcon } from 'lucide-react';
import type { ChannelType, RiskTier } from '../types/scan';

export const cn = (...inputs: ClassValue[]) => twMerge(clsx(inputs));

export const errorMessage = (err: unknown, fallback: string) =>
  err instanceof Error && err.message ? err.message : fallback;

export interface TierStyle {
  label: string;
  color: string;      // hex, for charts / svg
  text: string;
  bg: string;
  border: string;
  dot: string;
}

const TIERS: Record<RiskTier, TierStyle> = {
  Critical: { label: 'Critical', color: '#F43F5E', text: 'text-rose-300', bg: 'bg-rose-500/10', border: 'border-rose-500/30', dot: 'bg-rose-400' },
  High: { label: 'High', color: '#FB923C', text: 'text-orange-300', bg: 'bg-orange-500/10', border: 'border-orange-500/30', dot: 'bg-orange-400' },
  Medium: { label: 'Medium', color: '#FBBF24', text: 'text-amber-300', bg: 'bg-amber-500/10', border: 'border-amber-500/30', dot: 'bg-amber-400' },
  Low: { label: 'Low', color: '#34D399', text: 'text-emerald-300', bg: 'bg-emerald-500/10', border: 'border-emerald-500/30', dot: 'bg-emerald-400' },
};

/** Backend tiers are title-case, but older rows may be upper-case; normalise before lookup. */
export const tierStyle = (tier: string): TierStyle => {
  const key = (tier.charAt(0).toUpperCase() + tier.slice(1).toLowerCase()) as RiskTier;
  return TIERS[key] ?? TIERS.Low;
};

export const RISK_TIERS: RiskTier[] = ['Critical', 'High', 'Medium', 'Low'];

export interface ChannelMeta {
  label: string;
  short: string;
  icon: LucideIcon;
  tint: string; // text colour for the icon
}

export const CHANNELS: Record<ChannelType, ChannelMeta> = {
  email: { label: 'Email', short: 'Email', icon: Mail, tint: 'text-sky-300' },
  sms: { label: 'SMS', short: 'SMS', icon: MessageSquare, tint: 'text-cyan-300' },
  whatsapp: { label: 'WhatsApp', short: 'WhatsApp', icon: MessageCircle, tint: 'text-emerald-300' },
  qr: { label: 'QR Code', short: 'QR', icon: QrCode, tint: 'text-violet-300' },
};

export const channelMeta = (channel: string): ChannelMeta =>
  CHANNELS[channel.toLowerCase() as ChannelType] ?? CHANNELS.email;

/** Backend timestamps arrive as ISO strings, sometimes with " UTC" suffix or a space separator. */
const parseDate = (value?: string | null): Date | null => {
  if (!value) return null;
  const d = new Date(String(value).replace(' UTC', 'Z').replace(' ', 'T'));
  return isNaN(d.getTime()) ? null : d;
};

export const formatDate = (value?: string | null) =>
  parseDate(value)?.toLocaleDateString(undefined, { year: 'numeric', month: 'short', day: 'numeric' }) ?? (value || '—');

export const formatDateTime = (value?: string | null) =>
  parseDate(value)?.toLocaleString(undefined, { month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' }) ?? (value || '—');

/** UI gating only; the backend enforces access and reports the effective role (incl. ADMIN_EMAILS). */
export const isAdminUser = (user: { user_role?: string } | null) => user?.user_role === 'admin';

/** Axis/grid styling shared by every Recharts chart. */
export const chartAxis = { stroke: '#475569', fontSize: 11, tickLine: false, axisLine: false } as const;
export const chartGrid = { stroke: 'rgba(148,163,184,0.08)', vertical: false } as const;
