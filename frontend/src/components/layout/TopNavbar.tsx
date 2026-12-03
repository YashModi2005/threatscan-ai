import React, { useEffect, useRef, useState } from 'react';
import { AnimatePresence, motion } from 'framer-motion';
import { ChevronDown, LogOut, Menu, ScanLine, ShieldHalf } from 'lucide-react';
import type { User } from '../../types/scan';
import { cn } from '../../lib/ui';
import { Button } from '../ui/Button';
import { LogoMark } from '../ui/Logo';
import { navItem, type NavView } from './nav';

interface TopNavbarProps {
  activeView: NavView;
  user: User;
  isAdmin: boolean;
  onOpenMobileNav: () => void;
  onNewScan: () => void;
  onNavigate: (view: NavView) => void;
  onLogout: () => void;
}

const UserMenu: React.FC<Pick<TopNavbarProps, 'user' | 'isAdmin' | 'onLogout' | 'onNavigate'>> = ({ user, isAdmin, onLogout, onNavigate }) => {
  const [open, setOpen] = useState(false);
  const ref = useRef<HTMLDivElement>(null);
  const initial = user.display_name?.charAt(0)?.toUpperCase() || 'U';

  useEffect(() => {
    if (!open) return;
    const onDown = (e: MouseEvent) => { if (!ref.current?.contains(e.target as Node)) setOpen(false); };
    const onKey = (e: KeyboardEvent) => { if (e.key === 'Escape') setOpen(false); };
    document.addEventListener('mousedown', onDown);
    document.addEventListener('keydown', onKey);
    return () => { document.removeEventListener('mousedown', onDown); document.removeEventListener('keydown', onKey); };
  }, [open]);

  return (
    <div ref={ref} className="relative">
      <button
        onClick={() => setOpen((o) => !o)}
        aria-haspopup="menu"
        aria-expanded={open}
        className="flex items-center gap-2.5 rounded-xl border border-transparent py-1 pl-1 pr-2 transition hover:border-line hover:bg-white/[0.04]"
      >
        <span className="flex size-8 items-center justify-center rounded-lg bg-gradient-to-br from-sky-400 to-blue-600 text-sm font-semibold text-white">{initial}</span>
        <span className="hidden max-w-32 truncate text-[13px] font-medium text-slate-200 sm:block">{user.display_name}</span>
        <ChevronDown className={cn('hidden size-4 text-slate-500 transition-transform sm:block', open && 'rotate-180')} />
      </button>

      <AnimatePresence>
        {open && (
          <motion.div
            role="menu"
            initial={{ opacity: 0, y: -6, scale: 0.97 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            exit={{ opacity: 0, y: -6, scale: 0.97, transition: { duration: 0.12 } }}
            transition={{ duration: 0.18 }}
            className="absolute right-0 top-full z-50 mt-2 w-64 origin-top-right overflow-hidden rounded-xl border border-line-strong bg-ink-850 shadow-2xl"
          >
            <div className="border-b border-line p-4">
              <p className="truncate text-sm font-medium text-white">{user.display_name}</p>
              <p className="truncate text-xs text-slate-400">{user.phone_or_email}</p>
              <div className="mt-2 flex gap-1.5">
                <span className="rounded-md border border-line bg-white/[0.04] px-1.5 py-0.5 font-mono text-[10px] uppercase text-slate-400">{user.auth_provider}</span>
                <span className={cn('rounded-md border px-1.5 py-0.5 font-mono text-[10px] uppercase', isAdmin ? 'border-sky-400/30 bg-sky-400/10 text-sky-300' : 'border-line bg-white/[0.04] text-slate-400')}>
                  {user.user_role || 'analyst'}
                </span>
              </div>
            </div>
            <div className="p-1.5">
              {isAdmin && (
                <button role="menuitem" onClick={() => { setOpen(false); onNavigate('admin'); }} className="flex w-full items-center gap-2.5 rounded-lg px-3 py-2 text-[13px] text-slate-300 transition hover:bg-white/5 hover:text-white">
                  <ShieldHalf className="size-4 text-slate-500" /> Admin console
                </button>
              )}
              <button role="menuitem" onClick={() => { setOpen(false); onLogout(); }} className="flex w-full items-center gap-2.5 rounded-lg px-3 py-2 text-[13px] text-rose-300 transition hover:bg-rose-500/10">
                <LogOut className="size-4" /> Sign out
              </button>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
};

export const TopNavbar: React.FC<TopNavbarProps> = ({ activeView, user, isAdmin, onOpenMobileNav, onNewScan, onNavigate, onLogout }) => {
  const current = navItem(activeView);
  return (
    <header className="sticky top-0 z-20 flex h-16 items-center gap-3 border-b border-line bg-ink-950/95 px-4 sm:px-6">
      <button onClick={onOpenMobileNav} aria-label="Open navigation" className="-ml-1 rounded-lg p-2 text-slate-400 transition hover:bg-white/5 hover:text-white lg:hidden">
        <Menu className="size-5" />
      </button>
      <LogoMark className="size-7 lg:hidden" />

      <div className="min-w-0 flex-1">
        <AnimatePresence mode="wait" initial={false}>
          <motion.div key={activeView} initial={{ opacity: 0, y: 4 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0, y: -4 }} transition={{ duration: 0.18 }}>
            <p className="truncate text-sm font-semibold text-white">{current.label}</p>
            <p className="hidden truncate text-xs text-slate-500 sm:block">{current.description}</p>
          </motion.div>
        </AnimatePresence>
      </div>

      {activeView !== 'scan' && (
        <Button size="sm" variant="outline" icon={ScanLine} onClick={onNewScan} className="hidden sm:inline-flex">Quick scan</Button>
      )}
      <UserMenu user={user} isAdmin={isAdmin} onLogout={onLogout} onNavigate={onNavigate} />
    </header>
  );
};
