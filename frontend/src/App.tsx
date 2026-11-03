import React, { useState, useEffect, useCallback } from 'react';
import { AuthProvider, useAuth } from './context/AuthContext';
import { HeaderNav, type NavView } from './components/HeaderNav';
import { DashboardView } from './components/DashboardView';
import { HistoryRail } from './components/HistoryRail';
import { ScanComposer } from './components/ScanComposer';
import { StagedVerdictReveal } from './components/StagedVerdictReveal';
import { ScanHistoryView } from './components/ScanHistoryView';
import { TrendsView } from './components/TrendsView';
import { BenchmarkView } from './components/BenchmarkView';
import { AIAssistantView } from './components/AIAssistantView';
import { AuthModal } from './components/AuthModal';
import { WelcomeLandingView } from './components/WelcomeLandingView';
import { AdminDashboardView } from './components/AdminDashboardView';
import type { ChannelType, ScanResponse, ScanSummaryItem } from './types/scan';
import { api } from './services/api';
import { ShieldCheck, Loader2, AlertCircle, Lock, ArrowRight } from 'lucide-react';

const AppShell: React.FC = () => {
  const { user, logout, loading: authLoading, showAuthModal, setShowAuthModal } = useAuth();

  const getInitialView = (): NavView => {
    const p = typeof window !== 'undefined' ? window.location.pathname.replace(/^\//, '').toLowerCase() : '';
    if (p === 'scan') return 'scan';
    if (p === 'assistant') return 'assistant';
    if (p === 'history') return 'history';
    if (p === 'trends') return 'trends';
    if (p === 'benchmarks' || p === 'benchmark') return 'benchmark';
    if (p === 'admin') return 'admin';
    return 'dashboard';
  };

  const [activeView, setActiveViewRaw] = useState<NavView>(getInitialView);

  const setActiveView = useCallback((view: NavView) => {
    setActiveViewRaw(view);
    const slug = view === 'benchmark' ? 'benchmarks' : view;
    if (typeof window !== 'undefined' && window.location.pathname !== `/${slug}`) {
      window.history.pushState(null, '', `/${slug}`);
    }
  }, []);

  // Listen for browser forward/back buttons and handle /login
  useEffect(() => {
    const handlePopState = () => {
      const p = window.location.pathname.replace(/^\//, '').toLowerCase();
      if (p === 'scan') setActiveViewRaw('scan');
      else if (p === 'assistant') setActiveViewRaw('assistant');
      else if (p === 'history') setActiveViewRaw('history');
      else if (p === 'trends') setActiveViewRaw('trends');
      else if (p === 'benchmarks' || p === 'benchmark') setActiveViewRaw('benchmark');
      else if (p === 'admin') setActiveViewRaw('admin');
      else if (p === 'login' || p === 'register') {
        setShowAuthModal(true);
      } else {
        setActiveViewRaw('dashboard');
      }
    };
    window.addEventListener('popstate', handlePopState);
    
    const initialPath = window.location.pathname.replace(/^\//, '').toLowerCase();
    if (initialPath === 'login' || initialPath === 'register') {
      setShowAuthModal(true);
    }
    return () => window.removeEventListener('popstate', handlePopState);
  }, [setShowAuthModal]);

  const [scanHistory, setScanHistory] = useState<ScanSummaryItem[]>([]);
  const [activeScan, setActiveScan] = useState<ScanResponse | null>(null);
  const [activeScanId, setActiveScanId] = useState<string | null>(null);
  const [scanning, setScanning] = useState(false);
  const [scanError, setScanError] = useState<string | null>(null);
  const [showComposer, setShowComposer] = useState(true);

  const isUserAdmin =
    user?.user_role === 'admin' ||
    user?.phone_or_email?.toLowerCase().trim() === 'admin@threatscan.ai' ||
    user?.phone_or_email?.toLowerCase().trim() === 'admin@example.com';

  // Automatically switch to /admin view when admin is logged in and URL is /admin
  useEffect(() => {
    if (user && isUserAdmin) {
      const p = window.location.pathname.replace(/^\//, '').toLowerCase();
      if (p === 'admin') {
        setActiveViewRaw('admin');
      }
    }
  }, [user, isUserAdmin]);

  // Load scan history whenever user is authenticated
  useEffect(() => {
    if (user) {
      api.getScanHistory()
        .then(setScanHistory)
        .catch(() => setScanHistory([]));
    } else {
      setScanHistory([]);
      setActiveScan(null);
      setActiveScanId(null);
    }
  }, [user]);

  // Visitor sees Welcome Landing Page first; login modal opens only on user action (e.g. clicking 'Get Started / Login')


  const handleDeleteScan = useCallback(async (id: string) => {
    try {
      await api.deleteScan(id);
      setScanHistory(prev => prev.filter(s => s.id !== id));
      if (activeScanId === id) {
        setActiveScan(null);
        setActiveScanId(null);
        setShowComposer(true);
      }
    } catch (err) {
      console.error('Failed to delete scan:', err);
    }
  }, [activeScanId]);

  const handleScanSubmit = useCallback(async (
    channel: ChannelType,
    content?: string,
    file?: File,
    meta?: {
      is_forwarded_many_times?: boolean;
      is_group_chat?: boolean;
      has_apk_attachment?: boolean;
      email_subject?: string;
      email_sender?: string;
    }
  ) => {
    if (!user) {
      setShowAuthModal(true);
      return;
    }
    setScanning(true);
    setScanError(null);
    setShowComposer(false);
    setActiveScan(null);

    try {
      const result = await api.submitScan(channel, content, file, meta);
      setActiveScan(result);
      setActiveScanId(result.id);

      // Prepend to scan history state
      setScanHistory(prev => [{
        id: result.id,
        channel: result.channel,
        risk_score: result.risk_score,
        risk_tier: result.risk_tier,
        detected_category: result.detected_category,
        created_at: result.created_at,
      }, ...prev]);
    } catch (err: any) {
      const errMsg = err.message || '';
      if (errMsg.includes('Authentication token required') || errMsg.includes('Could not validate credentials') || errMsg.includes('Please sign in')) {
        logout();
        setShowAuthModal(true);
        return;
      }
      setScanError(errMsg || 'Scan analysis failed. Please try again.');
      setShowComposer(true);
    } finally {
      setScanning(false);
    }
  }, [user, logout, setShowAuthModal]);

  const handleSelectScan = useCallback(async (scanId: string) => {
    if (activeScanId === scanId && activeScan) {
      setActiveView('scan');
      setShowComposer(false);
      return;
    }
    setActiveScanId(scanId);
    setActiveScan(null);
    setShowComposer(false);
    setScanError(null);
    setActiveView('scan');
    try {
      const details = await api.getScanDetails(scanId);
      setActiveScan(details);
    } catch (err) {
      setScanError('Failed to load scan details.');
    }
  }, [activeScanId, activeScan]);

  const handleNewScan = useCallback(() => {
    setActiveScan(null);
    setActiveScanId(null);
    setShowComposer(true);
    setScanError(null);
    setActiveView('scan');
  }, []);

  if (authLoading) {
    return (
      <div className="min-h-screen bg-slate-50 flex items-center justify-center">
        <div className="flex flex-col items-center space-y-4">
          <div className="w-16 h-16 bg-blue-50 border-2 border-blue-200 rounded-3xl flex items-center justify-center shadow-lg shadow-blue-500/10 animate-pulse">
            <ShieldCheck className="w-8 h-8 text-blue-600" />
          </div>
          <p className="text-slate-600 font-mono text-xs font-semibold">Initializing ThreatScan AI Security Engine...</p>
        </div>
      </div>
    );
  }

  // ── Unauthenticated Visitor: Display Modern Welcome Landing Page First ──
  if (!user) {
    return (
      <>
        <WelcomeLandingView onGetStarted={() => setShowAuthModal(true)} />
        {showAuthModal && <AuthModal onClose={() => setShowAuthModal(false)} />}
      </>
    );
  }

  return (
    <div className="min-h-screen bg-[#F8FAFC] flex flex-col antialiased text-slate-900 selection:bg-blue-600 selection:text-white">
      
      {/* ─── 1. Sticky Enterprise Top Navigation Bar ─── */}
      <HeaderNav 
        activeView={activeView} 
        setActiveView={setActiveView} 
        onNewScan={handleNewScan} 
      />

      {/* ─── 2. Auth Modal ─── */}
      {showAuthModal && <AuthModal onClose={() => setShowAuthModal(false)} />}

      {/* ─── 3. Main Views Container ─── */}
      <div className="flex flex-1 overflow-hidden">
        
        {/* VIEW 1: EXECUTIVE DASHBOARD */}
        {activeView === 'dashboard' && (
          <main className="flex-1 overflow-y-auto">
            <DashboardView
              scans={scanHistory}
              onSelectScan={handleSelectScan}
              onNavigate={(view) => {
                if (view === 'scan') handleNewScan();
                else setActiveView(view);
              }}
            />
          </main>
        )}

        {/* VIEW 2: MULTI-CHANNEL SCANNER CONSOLE */}
        {activeView === 'scan' && (
          <div className="flex flex-1 w-full overflow-hidden">
            
            {/* Left Mini History Rail (Collapsible) */}
            {user && (
              <div className="hidden lg:block">
                <HistoryRail
                  scans={scanHistory}
                  activeScanId={activeScanId}
                  onSelectScan={handleSelectScan}
                  onNewScan={handleNewScan}
                  onDeleteScan={handleDeleteScan}
                />
              </div>
            )}

            {/* Main Scanner Workspace */}
            <main className="flex-1 overflow-y-auto">
              <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-6">
                
                {/* Unauthenticated prompt */}
                {!user && (
                  <div className="bg-white border border-slate-200 rounded-3xl p-8 sm:p-10 text-center shadow-card space-y-4">
                    <div className="w-16 h-16 bg-blue-50 border border-blue-200 rounded-2xl flex items-center justify-center mx-auto text-blue-600">
                      <Lock className="w-8 h-8" />
                    </div>
                    <div className="space-y-2 max-w-md mx-auto">
                      <h2 className="text-xl font-bold text-slate-900 font-heading">
                        Enterprise Threat Analysis Engine
                      </h2>
                      <p className="text-xs text-slate-500 leading-relaxed">
                        Sign in to analyze emails, SMS smishing, WhatsApp forward chains, and QR code quishing with zero-day ML detection.
                      </p>
                    </div>

                    <div className="grid grid-cols-3 gap-3 max-w-sm mx-auto pt-2">
                      <div className="p-3 bg-slate-50 rounded-xl border border-slate-200">
                        <p className="text-base font-bold text-blue-600 font-mono">94.8%</p>
                        <p className="text-[10px] text-slate-500 font-mono font-semibold">Zero-Day ML</p>
                      </div>
                      <div className="p-3 bg-slate-50 rounded-xl border border-slate-200">
                        <p className="text-base font-bold text-emerald-600 font-mono">+53.6%</p>
                        <p className="text-[10px] text-slate-500 font-mono font-semibold">vs Blocklist</p>
                      </div>
                      <div className="p-3 bg-slate-50 rounded-xl border border-slate-200">
                        <p className="text-base font-bold text-indigo-600 font-mono">4+ Langs</p>
                        <p className="text-[10px] text-slate-500 font-mono font-semibold">Supported</p>
                      </div>
                    </div>

                    <button
                      onClick={() => setShowAuthModal(true)}
                      className="inline-flex items-center space-x-2 px-6 py-3 bg-blue-600 hover:bg-blue-700 text-white font-bold rounded-xl text-xs shadow-md shadow-blue-600/20 transition-all active:scale-95"
                    >
                      <span>Sign In to Launch Scanner</span>
                      <ArrowRight className="w-4 h-4" />
                    </button>
                  </div>
                )}

                {/* Scan Composer */}
                {user && showComposer && (
                  <div className="space-y-4">
                    <div className="flex items-center justify-between">
                      <div className="flex items-center space-x-2">
                        <ShieldCheck className="w-5 h-5 text-blue-600" />
                        <h2 className="text-sm font-bold text-slate-800 uppercase tracking-wider font-heading">
                          Submit Threat Payload for Heuristic &amp; ML Forensics
                        </h2>
                      </div>
                    </div>
                    <ScanComposer onScanSubmit={handleScanSubmit} loading={scanning} />
                  </div>
                )}

                {/* Scanning Spinner Skeleton */}
                {scanning && (
                  <div className="bg-white border border-blue-200 rounded-3xl p-12 text-center shadow-card space-y-4 animate-in fade-in">
                    <div className="w-16 h-16 bg-blue-50 border-2 border-blue-200 rounded-2xl flex items-center justify-center mx-auto text-blue-600">
                      <Loader2 className="w-8 h-8 animate-spin" />
                    </div>
                    <div className="space-y-1">
                      <h3 className="text-base font-bold text-slate-900 font-heading">
                        Executing Deep Heuristic Forensics...
                      </h3>
                      <div className="space-y-1 text-xs text-slate-500 font-mono pt-1">
                        <p>✓ Calculating Shannon character entropy</p>
                        <p>✓ Querying ICANN RDAP domain registration age</p>
                        <p>✓ Computing AI risk factor attribution weights</p>
                      </div>
                    </div>
                    <div className="w-full max-w-xs mx-auto bg-slate-100 rounded-full h-2 overflow-hidden border border-slate-200">
                      <div className="h-full bg-blue-600 rounded-full animate-radar-sweep w-1/3" />
                    </div>
                  </div>
                )}

                {/* Error State */}
                {scanError && (
                  <div className="bg-rose-50 border border-rose-200 rounded-2xl p-4 flex items-start space-x-3 text-xs text-rose-700">
                    <AlertCircle className="w-5 h-5 text-rose-600 mt-0.5 shrink-0" />
                    <div>
                      <p className="font-bold">Scan Analysis Notice</p>
                      <p className="mt-0.5">{scanError}</p>
                    </div>
                  </div>
                )}

                {/* Active Scan Result */}
                {activeScan && !scanning && (
                  <div className="space-y-4 animate-in fade-in">
                    <div className="flex items-center justify-between">
                      <button
                        onClick={handleNewScan}
                        className="inline-flex items-center space-x-1.5 px-3.5 py-1.5 bg-slate-100 hover:bg-slate-200 text-slate-700 rounded-xl text-xs font-semibold transition-colors"
                      >
                        <span>← Submit Another Scan</span>
                      </button>
                    </div>
                    <StagedVerdictReveal scan={activeScan} />
                  </div>
                )}

              </div>
            </main>
          </div>
        )}

        {/* VIEW 3: AI SECURITY COPILOT (OLLAMA 3.1) */}
        {activeView === 'assistant' && (
          <main className="flex-1 overflow-y-auto px-4 sm:px-6 lg:px-8 py-8">
            <AIAssistantView />
          </main>
        )}

        {/* VIEW 4: FULL SCAN HISTORY AUDIT TABLE */}
        {activeView === 'history' && (
          <main className="flex-1 overflow-y-auto">
            {user ? (
              <ScanHistoryView
                scans={scanHistory}
                onSelectScan={handleSelectScan}
                onDeleteScan={handleDeleteScan}
                onNewScan={handleNewScan}
              />
            ) : (
              <div className="max-w-md mx-auto my-16 bg-white border border-slate-200 rounded-3xl p-8 text-center shadow-card space-y-4">
                <p className="text-xs text-slate-500">Sign in to view your scan history.</p>
                <button
                  onClick={() => setShowAuthModal(true)}
                  className="px-5 py-2.5 bg-blue-600 text-white font-bold rounded-xl text-xs"
                >
                  Sign In
                </button>
              </div>
            )}
          </main>
        )}

        {/* VIEW 5: THREAT TRENDS */}
        {activeView === 'trends' && (
          <main className="flex-1 overflow-y-auto">
            {user ? (
              <TrendsView />
            ) : (
              <div className="max-w-md mx-auto my-16 bg-white border border-slate-200 rounded-3xl p-8 text-center shadow-card space-y-4">
                <p className="text-xs text-slate-500">Sign in to view threat trend analytics.</p>
                <button
                  onClick={() => setShowAuthModal(true)}
                  className="px-5 py-2.5 bg-blue-600 text-white font-bold rounded-xl text-xs"
                >
                  Sign In
                </button>
              </div>
            )}
          </main>
        )}

        {/* VIEW 6: PROOF BENCHMARKS */}
        {activeView === 'benchmark' && (
          <main className="flex-1 overflow-y-auto">
            <BenchmarkView />
          </main>
        )}

        {/* VIEW 7: SECURITY ADMIN CONSOLE */}
        {activeView === 'admin' && (
          <main className="flex-1 overflow-y-auto">
            {isUserAdmin ? (
              <AdminDashboardView />
            ) : (
              <div className="max-w-md mx-auto my-16 bg-white border border-rose-200 rounded-3xl p-8 text-center shadow-card space-y-4">
                <div className="w-14 h-14 bg-rose-50 border border-rose-200 rounded-2xl flex items-center justify-center mx-auto text-rose-600">
                  <Lock className="w-7 h-7" />
                </div>
                <div>
                  <h3 className="text-base font-bold text-slate-900 font-heading">Access Denied</h3>
                  <p className="text-xs text-slate-500 mt-1">
                    Administrator privileges are required to access the Security Admin Console.
                  </p>
                </div>
                <button
                  onClick={() => setActiveView('dashboard')}
                  className="px-5 py-2.5 bg-blue-600 text-white font-bold rounded-xl text-xs hover:bg-blue-700 transition-colors"
                >
                  Return to Dashboard
                </button>
              </div>
            )}
          </main>
        )}

      </div>
    </div>
  );
};

const App: React.FC = () => (
  <AuthProvider>
    <AppShell />
  </AuthProvider>
);

export default App;
