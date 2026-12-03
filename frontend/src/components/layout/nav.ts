import { Activity, Bot, History, LayoutDashboard, ScanLine, ShieldHalf, TrendingUp, type LucideIcon } from 'lucide-react';

export type NavView = 'dashboard' | 'scan' | 'assistant' | 'history' | 'trends' | 'benchmark' | 'admin';

export interface NavItem {
  id: NavView;
  label: string;
  icon: LucideIcon;
  description: string;
}

export const NAV_GROUPS: { title: string; items: NavItem[] }[] = [
  {
    title: 'Workspace',
    items: [
      { id: 'dashboard', label: 'Dashboard', icon: LayoutDashboard, description: 'Overview of your scan activity' },
      { id: 'scan', label: 'Threat Scanner', icon: ScanLine, description: 'Analyze email, SMS, WhatsApp and QR payloads' },
      { id: 'history', label: 'Scan History', icon: History, description: 'Forensic record of every scan' },
    ],
  },
  {
    title: 'Intelligence',
    items: [
      { id: 'trends', label: 'Threat Trends', icon: TrendingUp, description: 'Platform-wide threat volume' },
      { id: 'benchmark', label: 'ML Benchmarks', icon: Activity, description: 'Detection model evaluation' },
      { id: 'assistant', label: 'AI Copilot', icon: Bot, description: 'Local Ollama security assistant' },
    ],
  },
];

export const ADMIN_ITEM: NavItem = { id: 'admin', label: 'Admin Console', icon: ShieldHalf, description: 'Security operations & user oversight' };

export const navItem = (id: NavView): NavItem =>
  id === 'admin' ? ADMIN_ITEM : NAV_GROUPS.flatMap((g) => g.items).find((i) => i.id === id) ?? NAV_GROUPS[0].items[0];

/** URL slug ↔ view. `/benchmark` is accepted as an alias of `/benchmarks`. */
export const viewToPath = (view: NavView) => `/${view === 'benchmark' ? 'benchmarks' : view}`;

export const pathToView = (pathname: string): NavView | null => {
  const p = pathname.replace(/^\//, '').toLowerCase();
  if (p === 'benchmarks' || p === 'benchmark') return 'benchmark';
  if (['scan', 'assistant', 'history', 'trends', 'admin', 'dashboard'].includes(p)) return p as NavView;
  return null;
};
