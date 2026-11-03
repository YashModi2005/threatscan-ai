import React, { useState, useRef, useEffect } from 'react';
import { useAuth } from '../context/AuthContext';
import { 
  ShieldCheck, 
  LayoutDashboard, 
  ScanLine, 
  Bot, 
  History, 
  TrendingUp, 
  Activity, 
  LogOut, 
  User as UserIcon, 
  Menu, 
  X,
  ChevronDown,
  ChevronRight,
  Lock
} from 'lucide-react';

export type NavView = 'dashboard' | 'scan' | 'assistant' | 'history' | 'trends' | 'benchmark' | 'admin';

interface HeaderNavProps {
  activeView: NavView;
  setActiveView: (view: NavView) => void;
  onNewScan?: () => void;
}

export const HeaderNav: React.FC<HeaderNavProps> = ({ activeView, setActiveView, onNewScan }) => {
  const { user, logout, setShowAuthModal } = useAuth();
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const [moreDropdownOpen, setMoreDropdownOpen] = useState(false);
  const moreDropdownRef = useRef<HTMLDivElement>(null);

  // Close dropdown on outside click
  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      if (moreDropdownRef.current && !moreDropdownRef.current.contains(event.target as Node)) {
        setMoreDropdownOpen(false);
      }
    };
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  const primaryNavItems: { id: NavView; label: string; icon: React.ComponentType<{ className?: string }>; badge?: string }[] = [
    { id: 'dashboard', label: 'Dashboard', icon: LayoutDashboard },
    { id: 'scan', label: 'Scanner', icon: ScanLine },
    { id: 'assistant', label: 'AI Copilot', icon: Bot, badge: 'Ollama' },
    { id: 'history', label: 'History', icon: History },
  ];

  const secondaryNavItems: { id: NavView; label: string; icon: React.ComponentType<{ className?: string }> }[] = [
    { id: 'trends', label: 'Threat Trends', icon: TrendingUp },
    { id: 'benchmark', label: 'ML Benchmarks', icon: Activity },
  ];

  const allNavItems = [...primaryNavItems, ...secondaryNavItems];

  const isUserAdmin =
    user?.user_role === 'admin' ||
    user?.phone_or_email?.toLowerCase().trim() === 'admin@threatscan.ai' ||
    user?.phone_or_email?.toLowerCase().trim() === 'admin@example.com';

  const handleNavClick = (viewId: NavView) => {
    setActiveView(viewId);
    setMobileMenuOpen(false);
    setMoreDropdownOpen(false);
  };

  const isMoreActive = activeView === 'trends' || activeView === 'benchmark';

  return (
    <header className="sticky top-0 z-50 h-16 glass-nav border-b border-slate-200 shadow-sm transition-all select-none">
      <div className="max-w-7xl mx-auto h-full px-4 sm:px-6 lg:px-8 flex items-center justify-between">
        
        {/* ─── 1. Brand Logo (Single-Line, No Subtitle) ─── */}
        <div 
          onClick={() => handleNavClick('dashboard')} 
          className="flex items-center space-x-2.5 shrink-0 cursor-pointer group whitespace-nowrap"
        >
          <div className="w-8 h-8 rounded-lg bg-gradient-to-tr from-blue-600 to-cyan-500 p-0.5 shadow-sm group-hover:shadow-blue-500/25 transition-all">
            <div className="w-full h-full bg-white rounded-[6px] flex items-center justify-center">
              <ShieldCheck className="w-4 h-4 text-blue-600 group-hover:scale-105 transition-transform" />
            </div>
          </div>
          <div className="flex items-center space-x-1.5">
            <span className="font-heading font-extrabold text-base tracking-tight text-slate-900">
              ThreatScan<span className="text-blue-600">AI</span>
            </span>
            {activeView === 'admin' ? (
              <span className="inline-flex items-center px-2 py-0.5 rounded-md text-[9px] font-bold bg-slate-900 text-white font-mono tracking-wider">
                ADMIN CONSOLE
              </span>
            ) : (
              <span className="inline-flex items-center px-1.5 py-0.2 rounded-full text-[9px] font-semibold bg-blue-50 text-blue-700 border border-blue-200">
                v1.0
              </span>
            )}
          </div>
        </div>

        {/* ─── 2. Main Desktop Navigation (Single-Line, No Wrap, Fixed Height) ─── */}
        {activeView === 'admin' ? (
          <div className="hidden md:flex items-center space-x-2 bg-slate-100/90 px-3.5 py-1.5 rounded-xl border border-slate-200/90 text-xs font-semibold text-slate-700">
            <ShieldCheck className="w-3.5 h-3.5 text-blue-600" />
            <span>Security Operations &amp; Administration</span>
          </div>
        ) : (
        <nav className="hidden md:flex items-center space-x-1 bg-slate-100/90 p-1 rounded-xl border border-slate-200/90 shadow-inner shrink-0">
          
          {/* Primary Nav Items */}
          {primaryNavItems.map((item) => {
            const Icon = item.icon;
            const isActive = activeView === item.id;
            return (
              <button
                key={item.id}
                onClick={() => handleNavClick(item.id)}
                className={`flex items-center space-x-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold whitespace-nowrap transition-all duration-150 ${
                  isActive
                    ? 'bg-white text-blue-600 shadow-sm border border-slate-200/80 font-bold'
                    : 'text-slate-600 hover:text-slate-900 hover:bg-slate-200/60'
                }`}
              >
                <Icon className={`w-3.5 h-3.5 shrink-0 ${isActive ? 'text-blue-600' : 'text-slate-500'}`} />
                <span className="whitespace-nowrap">{item.label}</span>
                {item.badge && (
                  <span className={`text-[8px] px-1 py-0.2 rounded font-mono font-bold uppercase tracking-wider ${
                    isActive ? 'bg-cyan-50 text-cyan-700 border border-cyan-200' : 'bg-slate-200 text-slate-600'
                  }`}>
                    {item.badge}
                  </span>
                )}
              </button>
            );
          })}

          {/* Full Screen Items (Hidden on medium desktop, shown on large/xl) */}
          <div className="hidden lg:flex items-center space-x-1">
            {secondaryNavItems.map((item) => {
              const Icon = item.icon;
              const isActive = activeView === item.id;
              return (
                <button
                  key={item.id}
                  onClick={() => handleNavClick(item.id)}
                  className={`flex items-center space-x-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold whitespace-nowrap transition-all duration-150 ${
                    isActive
                      ? 'bg-white text-blue-600 shadow-sm border border-slate-200/80 font-bold'
                      : 'text-slate-600 hover:text-slate-900 hover:bg-slate-200/60'
                  }`}
                >
                  <Icon className={`w-3.5 h-3.5 shrink-0 ${isActive ? 'text-blue-600' : 'text-slate-500'}`} />
                  <span className="whitespace-nowrap">{item.label}</span>
                </button>
              );
            })}
          </div>

          {/* Overflow "More ▾" Dropdown for medium desktop screens */}
          <div className="relative lg:hidden" ref={moreDropdownRef}>
            <button
              onClick={() => setMoreDropdownOpen(!moreDropdownOpen)}
              className={`flex items-center space-x-1 px-2.5 py-1.5 rounded-lg text-xs font-semibold whitespace-nowrap transition-all duration-150 ${
                isMoreActive
                  ? 'bg-white text-blue-600 shadow-sm border border-slate-200/80 font-bold'
                  : 'text-slate-600 hover:text-slate-900 hover:bg-slate-200/60'
              }`}
            >
              <span>More</span>
              <ChevronDown className="w-3 h-3 shrink-0" />
            </button>

            {moreDropdownOpen && (
              <div className="absolute right-0 mt-2 w-44 bg-white rounded-xl shadow-xl border border-slate-200 py-1.5 z-50 animate-in fade-in zoom-in-95 duration-150">
                {secondaryNavItems.map((item) => {
                  const Icon = item.icon;
                  const isActive = activeView === item.id;
                  return (
                    <button
                      key={item.id}
                      onClick={() => handleNavClick(item.id)}
                      className={`w-full flex items-center space-x-2 px-3 py-2 text-xs font-semibold text-left transition-colors ${
                        isActive
                          ? 'bg-blue-50 text-blue-600 font-bold'
                          : 'text-slate-700 hover:bg-slate-50'
                      }`}
                    >
                      <Icon className={`w-3.5 h-3.5 ${isActive ? 'text-blue-600' : 'text-slate-500'}`} />
                      <span className="whitespace-nowrap">{item.label}</span>
                    </button>
                  );
                })}
              </div>
            )}
          </div>

        </nav>
        )}

        {/* ─── 3. Right Profile & Actions (Single-Line, No Wrap) ─── */}
        <div className="hidden sm:flex items-center space-x-2.5 shrink-0 whitespace-nowrap">
          {activeView === 'admin' ? (
            <button
              onClick={() => handleNavClick('dashboard')}
              className="inline-flex items-center space-x-1.5 px-3 py-1.5 rounded-lg bg-blue-50 hover:bg-blue-100 text-blue-700 font-bold text-xs border border-blue-200 transition-colors shadow-sm cursor-pointer"
            >
              <LayoutDashboard className="w-3.5 h-3.5" />
              <span>← Return to User App</span>
            </button>
          ) : (
            <>
              {activeView !== 'scan' && (
                <button
                  onClick={() => {
                    if (onNewScan) onNewScan();
                    setActiveView('scan');
                  }}
                  className="inline-flex items-center space-x-1 px-3 py-1.5 rounded-lg bg-blue-50 hover:bg-blue-100 text-blue-700 font-semibold text-xs border border-blue-200 transition-colors shadow-sm whitespace-nowrap"
                >
                  <ScanLine className="w-3 h-3 shrink-0" />
                  <span>Quick Scan</span>
                </button>
              )}

              {/* Admin Console (Sleek Executive Dark Styling, no neon purple) */}
              {isUserAdmin && (
                <button
                  onClick={() => handleNavClick('admin')}
                  className="inline-flex items-center space-x-1.5 px-3 py-1.5 rounded-lg text-xs font-bold bg-slate-900 hover:bg-slate-800 text-white shadow-sm border border-slate-800 transition-all active:scale-95 whitespace-nowrap cursor-pointer"
                >
                  <Lock className="w-3.5 h-3.5 text-blue-400" />
                  <span>Admin Console</span>
                  <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-pulse ml-0.5" />
                </button>
              )}
            </>
          )}

          {user ? (
            <div className="flex items-center space-x-2 bg-white border border-slate-200 rounded-lg px-2.5 py-1 shadow-sm whitespace-nowrap">
              <div className="w-6 h-6 rounded-md bg-blue-600 flex items-center justify-center text-white text-[10px] font-bold font-mono shrink-0">
                {user.display_name?.charAt(0)?.toUpperCase() || 'U'}
              </div>
              <span className="text-xs font-semibold text-slate-800 truncate max-w-[90px]">
                {user.display_name}
              </span>
              {isUserAdmin && (
                <span className="text-[9px] px-1.5 py-0.2 font-mono font-bold uppercase bg-slate-900 text-white rounded">
                  Admin
                </span>
              )}
              <button
                onClick={logout}
                title="Sign Out"
                className="p-1 text-slate-400 hover:text-rose-600 hover:bg-rose-50 rounded transition-colors ml-1"
              >
                <LogOut className="w-3.5 h-3.5" />
              </button>
            </div>
          ) : (
            <button
              onClick={() => setShowAuthModal(true)}
              className="inline-flex items-center space-x-1.5 px-3.5 py-1.5 bg-blue-600 hover:bg-blue-700 text-white rounded-lg text-xs font-semibold transition-all shadow-sm shadow-blue-600/20 active:scale-95 whitespace-nowrap"
            >
              <UserIcon className="w-3 h-3 shrink-0" />
              <span>Sign In</span>
            </button>
          )}
        </div>

        {/* Mobile Hamburger Toggle */}
        <div className="flex md:hidden items-center">
          <button
            onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
            className="p-2 rounded-lg text-slate-600 hover:text-slate-900 hover:bg-slate-100 border border-slate-200"
          >
            {mobileMenuOpen ? <X className="w-4 h-4" /> : <Menu className="w-4 h-4" />}
          </button>
        </div>

      </div>

      {/* ─── Mobile Dropdown Menu ─── */}
      {mobileMenuOpen && (
        <div className="md:hidden border-t border-slate-200 bg-white/95 backdrop-blur-xl px-4 pt-2.5 pb-4 space-y-1.5 shadow-xl animate-in fade-in slide-in-from-top-2 duration-150">
          <div className="grid grid-cols-1 gap-1">
            {allNavItems.map((item) => {
              const Icon = item.icon;
              const isActive = activeView === item.id;
              return (
                <button
                  key={item.id}
                  onClick={() => handleNavClick(item.id)}
                  className={`flex items-center justify-between px-3 py-2 rounded-lg text-xs font-semibold transition-all whitespace-nowrap ${
                    isActive
                      ? 'bg-blue-50 text-blue-600 border border-blue-200'
                      : 'text-slate-700 hover:bg-slate-50'
                  }`}
                >
                  <div className="flex items-center space-x-2.5">
                    <Icon className={`w-3.5 h-3.5 ${isActive ? 'text-blue-600' : 'text-slate-500'}`} />
                    <span>{item.label}</span>
                  </div>
                  <ChevronRight className="w-3.5 h-3.5 text-slate-400" />
                </button>
              );
            })}

            {/* Mobile Admin Link */}
            {isUserAdmin && (
              <button
                onClick={() => handleNavClick(activeView === 'admin' ? 'dashboard' : 'admin')}
                className="flex items-center justify-between px-3 py-2.5 rounded-lg text-xs font-bold transition-all whitespace-nowrap bg-slate-900 text-white shadow-sm"
              >
                <div className="flex items-center space-x-2.5">
                  <Lock className="w-3.5 h-3.5 text-blue-400" />
                  <span>{activeView === 'admin' ? '← Return to User App' : 'Security Admin Console'}</span>
                </div>
                <span className="text-[9px] uppercase tracking-wider font-mono px-2 py-0.5 rounded bg-blue-600 text-white font-bold">Admin</span>
              </button>
            )}
          </div>

          {/* Mobile User Profile / Sign In */}
          <div className="pt-2 border-t border-slate-200">
            {user ? (
              <div className="flex items-center justify-between p-2.5 bg-slate-50 rounded-lg border border-slate-200">
                <div className="flex items-center space-x-2.5">
                  <div className="w-7 h-7 rounded-md bg-blue-600 text-white flex items-center justify-center text-xs font-bold font-mono">
                    {user.display_name?.charAt(0)?.toUpperCase() || 'U'}
                  </div>
                  <div>
                    <p className="text-xs font-semibold text-slate-900">{user.display_name}</p>
                    <p className="text-[10px] text-slate-500">{user.phone_or_email}</p>
                  </div>
                </div>
                <button
                  onClick={logout}
                  className="px-2.5 py-1 text-xs font-semibold text-rose-600 bg-rose-50 hover:bg-rose-100 rounded-md border border-rose-200"
                >
                  Logout
                </button>
              </div>
            ) : (
              <button
                onClick={() => {
                  setMobileMenuOpen(false);
                  setShowAuthModal(true);
                }}
                className="w-full flex items-center justify-center space-x-1.5 py-2 bg-blue-600 text-white rounded-lg text-xs font-semibold shadow-sm"
              >
                <UserIcon className="w-3.5 h-3.5" />
                <span>Sign In / Register</span>
              </button>
            )}
          </div>
        </div>
      )}
    </header>
  );
};
