import React, { useEffect } from 'react';
import { AnimatePresence, motion } from 'framer-motion';
import { Plus, X } from 'lucide-react';
import { cn } from '../../lib/ui';
import { Logo } from '../ui/Logo';
import { Button } from '../ui/Button';
import { ADMIN_ITEM, NAV_GROUPS, type NavItem, type NavView } from './nav';

interface SidebarProps {
  activeView: NavView;
  onNavigate: (view: NavView) => void;
  onNewScan: () => void;
  isAdmin: boolean;
  mobileOpen: boolean;
  onCloseMobile: () => void;
}

const NavLink: React.FC<{ item: NavItem; active: boolean; onClick: () => void; layoutGroup: string }> = ({ item, active, onClick, layoutGroup }) => {
  const Icon = item.icon;
  return (
    <button
      onClick={onClick}
      aria-current={active ? 'page' : undefined}
      className={cn(
        'group relative isolate flex w-full items-center gap-3 rounded-xl px-3 py-2.5 text-[13.5px] font-medium transition-colors duration-200',
        active ? 'text-white' : 'text-slate-400 hover:bg-white/[0.04] hover:text-slate-100',
      )}
    >
      {active && (
        <motion.span
          layoutId={`nav-active-${layoutGroup}`}
          transition={{ type: 'spring', stiffness: 420, damping: 36 }}
          className="absolute inset-0 -z-10 rounded-xl border border-sky-400/20 bg-gradient-to-r from-sky-400/[0.14] to-sky-400/[0.03]"
        >
          <span className="absolute inset-y-2 left-0 w-0.5 rounded-full bg-sky-300 shadow-[0_0_12px_rgb(125_211_252)]" />
        </motion.span>
      )}
      <Icon className={cn('size-[18px] shrink-0 transition-transform duration-200 group-hover:scale-110', active ? 'text-sky-300' : 'text-slate-500 group-hover:text-slate-300')} />
      {item.label}
    </button>
  );
};

const SidebarContent: React.FC<Omit<SidebarProps, 'mobileOpen'> & { layoutGroup: string }> = ({ activeView, onNavigate, onNewScan, isAdmin, onCloseMobile, layoutGroup }) => {
  const go = (v: NavView) => { onNavigate(v); onCloseMobile(); };
  return (
    <div className="flex h-full flex-col">
      <div className="flex h-16 items-center justify-between px-5">
        <button onClick={() => go('dashboard')} aria-label="ThreatScan AI home" className="rounded-lg">
          <Logo />
        </button>
        <button onClick={onCloseMobile} aria-label="Close navigation" className="rounded-lg p-2 text-slate-400 hover:bg-white/5 hover:text-white lg:hidden">
          <X className="size-5" />
        </button>
      </div>

      <div className="px-4 pb-2 pt-3">
        <Button className="w-full" icon={Plus} onClick={() => { onNewScan(); onCloseMobile(); }}>New scan</Button>
      </div>

      <nav className="flex-1 space-y-6 overflow-y-auto px-3 py-4" aria-label="Main">
        {NAV_GROUPS.map((group) => (
          <div key={group.title} className="space-y-1">
            <p className="px-3 pb-1 font-mono text-[10.5px] uppercase tracking-[0.12em] text-slate-600">{group.title}</p>
            {group.items.map((item) => (
              <NavLink key={item.id} item={item} active={activeView === item.id} onClick={() => go(item.id)} layoutGroup={layoutGroup} />
            ))}
          </div>
        ))}
        {isAdmin && (
          <div className="space-y-1">
            <p className="px-3 pb-1 font-mono text-[10.5px] uppercase tracking-[0.12em] text-slate-600">Administration</p>
            <NavLink item={ADMIN_ITEM} active={activeView === 'admin'} onClick={() => go('admin')} layoutGroup={layoutGroup} />
          </div>
        )}
      </nav>

      <div className="m-3 rounded-xl border border-line bg-white/[0.02] p-3.5 text-xs leading-relaxed text-slate-500">
        <p className="font-medium text-slate-300">Four channels, one engine</p>
        Email, SMS, WhatsApp and QR payloads share the same URL forensics and ML scoring pipeline.
      </div>
    </div>
  );
};

export const Sidebar: React.FC<SidebarProps> = (props) => {
  const { mobileOpen, onCloseMobile } = props;
  useEffect(() => {
    if (!mobileOpen) return;
    const onKey = (e: KeyboardEvent) => { if (e.key === 'Escape') onCloseMobile(); };
    document.addEventListener('keydown', onKey);
    return () => document.removeEventListener('keydown', onKey);
  }, [mobileOpen, onCloseMobile]);

  return (
  <>
    <aside className="fixed inset-y-0 left-0 z-30 hidden w-64 border-r border-line bg-ink-900 lg:block">
      <SidebarContent {...props} layoutGroup="desktop" />
    </aside>

    <AnimatePresence>
      {props.mobileOpen && (
        <div className="fixed inset-0 z-50 lg:hidden">
          <motion.div
            className="absolute inset-0 bg-ink-950/70 backdrop-blur-sm"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            onClick={props.onCloseMobile}
          />
          <motion.aside
            className="absolute inset-y-0 left-0 w-72 max-w-[85vw] border-r border-line bg-ink-900 shadow-2xl"
            initial={{ x: '-100%' }}
            animate={{ x: 0, transition: { type: 'spring', stiffness: 380, damping: 38 } }}
            exit={{ x: '-100%', transition: { duration: 0.2 } }}
          >
            <SidebarContent {...props} layoutGroup="mobile" />
          </motion.aside>
        </div>
      )}
    </AnimatePresence>
  </>
  );
};
