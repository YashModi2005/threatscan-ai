import React, { useState, useEffect, useCallback, lazy, Suspense } from 'react';
import { AnimatePresence, MotionConfig, motion } from 'framer-motion';
import { AuthProvider, useAuth } from './context/AuthContext';
import { Sidebar } from './components/layout/Sidebar';
import { TopNavbar } from './components/layout/TopNavbar';
import { pathToView, viewToPath, type NavView } from './components/layout/nav';
import { ScannerView } from './components/scanner/ScannerView';
import { ScanHistoryView } from './components/ScanHistoryView';
import { AuthModal, type AuthTab } from './components/AuthModal';
import { WelcomeLandingView } from './components/WelcomeLandingView';
import { ConfirmDialog } from './components/ui/Modal';
import { EmptyState } from './components/ui/States';
import { Button } from './components/ui/Button';
import { LogoMark } from './components/ui/Logo';
import { pageTransition } from './lib/motion';
import { errorMessage, isAdminUser } from './lib/ui';
import type { ChannelType, ScanResponse, ScanSummaryItem } from './types/scan';
import { api, ApiError } from './services/api';
import { Lock } from 'lucide-react';

// Chart-heavy views load on demand so Recharts stays out of the landing-page bundle
const DashboardView = lazy(() => import('./components/DashboardView').then(m => ({ default: m.DashboardView })));
const TrendsView = lazy(() => import('./components/TrendsView').then(m => ({ default: m.TrendsView })));
const BenchmarkView = lazy(() => import('./components/BenchmarkView').then(m => ({ default: m.BenchmarkView })));
const AIAssistantView = lazy(() => import('./components/AIAssistantView').then(m => ({ default: m.AIAssistantView })));
const AdminDashboardView = lazy(() => import('./components/AdminDashboardView').then(m => ({ default: m.AdminDashboardView })));

const ViewFallback = () => (
  <div className="space-y-4" aria-busy="true" aria-label="Loading view">
    <div className="skeleton h-8 w-56" />
    <div className="skeleton h-64 w-full" />
  </div>
);

type ScanMeta = Parameters<typeof api.submitScan>[3];

const isAuthPath = () => /^\/(login|register)$/i.test(window.location.pathname);
const pathAuthTab = (): AuthTab => (/^\/register$/i.test(window.location.pathname) ? 'register' : 'signin');

const AppShell: React.FC = () => {
  const { user, logout, loading: authLoading, showAuthModal, setShowAuthModal } = useAuth();
  const [authTab, setAuthTab] = useState<AuthTab>(pathAuthTab);

  const [activeView, setActiveViewRaw] = useState<NavView>(() => pathToView(window.location.pathname) ?? 'dashboard');
  const [mobileNavOpen, setMobileNavOpen] = useState(false);

  const setActiveView = useCallback((view: NavView) => {
    setActiveViewRaw(view);
    const path = viewToPath(view);
    if (window.location.pathname !== path) window.history.pushState(null, '', path);
    window.scrollTo({ top: 0 });
  }, []);

  // Browser back/forward, and /login or /register opening the auth dialog
  useEffect(() => {
    const handlePopState = () => {
      if (isAuthPath()) { setAuthTab(pathAuthTab()); setShowAuthModal(true); }
      else setActiveViewRaw(pathToView(window.location.pathname) ?? 'dashboard');
    };
    window.addEventListener('popstate', handlePopState);
    if (isAuthPath()) setShowAuthModal(true);
    return () => window.removeEventListener('popstate', handlePopState);
  }, [setShowAuthModal]);

  // Only the latest few scans live here (dashboard list, scanner rail). History pages and dashboard
  // totals are fetched from the server; dataVersion tells those views to refetch after a scan or delete.
  const [recentScans, setRecentScans] = useState<ScanSummaryItem[]>([]);
  const [recentLoading, setRecentLoading] = useState(false);
  const [dataVersion, setDataVersion] = useState(0);
  const [activeScan, setActiveScan] = useState<ScanResponse | null>(null);
  const [activeScanId, setActiveScanId] = useState<string | null>(null);
  const [scanning, setScanning] = useState(false);
  const [scanningChannel, setScanningChannel] = useState<ChannelType>('email');
  const [scanError, setScanError] = useState<string | null>(null);
  const [showComposer, setShowComposer] = useState(true);

  const [pendingDelete, setPendingDelete] = useState<string | null>(null);
  const [deleting, setDeleting] = useState(false);
  const [deleteError, setDeleteError] = useState<string | null>(null);

  const isUserAdmin = isAdminUser(user);

  // /login and /register don't map to a view, so the app opened on the dashboard
  useEffect(() => {
    if (user && isAuthPath()) window.history.replaceState(null, '', viewToPath('dashboard'));
    if (!user) {
      setRecentScans([]);
      setActiveScan(null);
      setActiveScanId(null);
    }
  }, [user]);

  const userId = user?.id;
  useEffect(() => {
    if (!userId) return;
    let cancelled = false;
    setRecentLoading(true);
    api.getRecentScans(8)
      .then((rows) => { if (!cancelled) setRecentScans(rows); })
      .catch(() => { if (!cancelled) setRecentScans([]); })
      .finally(() => { if (!cancelled) setRecentLoading(false); });
    return () => { cancelled = true; };
  }, [userId, dataVersion]);

  const confirmDelete = useCallback(async () => {
    if (!pendingDelete) return;
    setDeleting(true);
    setDeleteError(null);
    try {
      await api.deleteScan(pendingDelete);
      setRecentScans(prev => prev.filter(s => s.id !== pendingDelete));
      setDataVersion(v => v + 1);
      if (activeScanId === pendingDelete) {
        setActiveScan(null);
        setActiveScanId(null);
        setShowComposer(true);
      }
      setPendingDelete(null);
    } catch (err) {
      setDeleteError(errorMessage(err, 'Failed to delete scan.'));
    } finally {
      setDeleting(false);
    }
  }, [pendingDelete, activeScanId]);

  const requestDelete = useCallback((id: string) => {
    setDeleteError(null);
    setPendingDelete(id);
  }, []);

  const handleScanSubmit = useCallback(async (channel: ChannelType, content?: string, file?: File, meta?: ScanMeta) => {
    if (!user) {
      setShowAuthModal(true);
      return;
    }
    setScanning(true);
    setScanningChannel(channel);
    setScanError(null);
    setShowComposer(false);
    setActiveScan(null);

    try {
      const result = await api.submitScan(channel, content, file, meta);
      setActiveScan(result);
      setActiveScanId(result.id);
      setRecentScans(prev => [{
        id: result.id,
        channel: result.channel,
        risk_score: result.risk_score,
        risk_tier: result.risk_tier,
        detected_category: result.detected_category,
        created_at: result.created_at,
      }, ...prev].slice(0, 8));
      setDataVersion(v => v + 1);
    } catch (err) {
      // 401 is handled globally (AuthContext signs out and reopens sign-in)
      if (err instanceof ApiError && err.status === 401) return;
      setScanError(errorMessage(err, 'Scan analysis failed. Please try again.'));
      setShowComposer(true);
    } finally {
      setScanning(false);
    }
  }, [user, setShowAuthModal]);

  const handleSelectScan = useCallback(async (scanId: string) => {
    setActiveView('scan');
    if (activeScanId === scanId && activeScan) {
      setShowComposer(false);
      return;
    }
    setActiveScanId(scanId);
    setActiveScan(null);
    setShowComposer(false);
    setScanError(null);
    try {
      setActiveScan(await api.getScanDetails(scanId));
    } catch {
      setScanError('Failed to load scan details.');
      setShowComposer(true);
    }
  }, [activeScanId, activeScan, setActiveView]);

  const handleNewScan = useCallback(() => {
    setActiveScan(null);
    setActiveScanId(null);
    setShowComposer(true);
    setScanError(null);
    setActiveView('scan');
  }, [setActiveView]);

  if (authLoading) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-ink-950">
        <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="flex flex-col items-center gap-4">
          <LogoMark className="size-12 animate-pulse" />
          <p className="font-mono text-xs text-slate-500">Restoring secure session…</p>
        </motion.div>
      </div>
    );
  }

  if (!user) {
    return (
      <>
        <WelcomeLandingView onOpenAuth={(tab) => { setAuthTab(tab); setShowAuthModal(true); }} />
        <AuthModal open={showAuthModal} onClose={() => setShowAuthModal(false)} initialTab={authTab} />
      </>
    );
  }

  const renderView = () => {
    switch (activeView) {
      case 'dashboard':
        return (
          <DashboardView
            user={user}
            recentScans={recentScans}
            recentLoading={recentLoading}
            refreshKey={dataVersion}
            onSelectScan={handleSelectScan}
            onNavigate={(view) => (view === 'scan' ? handleNewScan() : setActiveView(view))}
          />
        );
      case 'scan':
        return (
          <ScannerView
            scans={recentScans}
            activeScan={activeScan}
            activeScanId={activeScanId}
            scanning={scanning}
            scanningChannel={scanningChannel}
            scanError={scanError}
            showComposer={showComposer}
            onSubmit={handleScanSubmit}
            onSelectScan={handleSelectScan}
            onNewScan={handleNewScan}
            onDeleteScan={requestDelete}
            onDismissError={() => setScanError(null)}
          />
        );
      case 'assistant':
        return <AIAssistantView />;
      case 'history':
        return (
          <ScanHistoryView
            refreshKey={dataVersion}
            onSelectScan={handleSelectScan}
            onDeleteScan={requestDelete}
            onNewScan={handleNewScan}
          />
        );
      case 'trends':
        return <TrendsView />;
      case 'benchmark':
        return <BenchmarkView />;
      case 'admin':
        return isUserAdmin ? <AdminDashboardView /> : (
          <div className="panel mx-auto mt-10 max-w-md">
            <EmptyState
              icon={Lock}
              title="Administrator access required"
              description="The Security Admin Console is only available to accounts with the admin role."
              action={<Button onClick={() => setActiveView('dashboard')}>Return to dashboard</Button>}
            />
          </div>
        );
    }
  };

  return (
    <div className="relative min-h-screen bg-ink-950 text-slate-200">
      {/* Ambient backdrop: two soft glows and a faded grid */}
      <div aria-hidden className="pointer-events-none fixed inset-0 overflow-hidden">
        {/* Radial gradients instead of blur filters: same glow, no per-frame GPU cost */}
        <div className="absolute -top-56 left-1/3 size-[44rem] bg-[radial-gradient(closest-side,rgb(14_165_233/0.09),transparent)]" />
        <div className="absolute -bottom-56 right-0 size-[38rem] bg-[radial-gradient(closest-side,rgb(37_99_235/0.08),transparent)]" />
        <div className="grid-backdrop absolute inset-0 [mask-image:radial-gradient(ellipse_at_top,black,transparent_70%)]" />
      </div>

      <Sidebar
        activeView={activeView}
        onNavigate={setActiveView}
        onNewScan={handleNewScan}
        isAdmin={isUserAdmin}
        mobileOpen={mobileNavOpen}
        onCloseMobile={() => setMobileNavOpen(false)}
      />

      <div className="relative lg:pl-64">
        <TopNavbar
          activeView={activeView}
          user={user}
          isAdmin={isUserAdmin}
          onOpenMobileNav={() => setMobileNavOpen(true)}
          onNewScan={handleNewScan}
          onNavigate={setActiveView}
          onLogout={logout}
        />
        <main className="mx-auto w-full max-w-7xl px-4 py-6 sm:px-6 lg:px-8 lg:py-8">
          <AnimatePresence mode="wait">
            <motion.div key={activeView} {...pageTransition}>
              <Suspense fallback={<ViewFallback />}>{renderView()}</Suspense>
            </motion.div>
          </AnimatePresence>
        </main>
      </div>

      <AuthModal open={showAuthModal} onClose={() => setShowAuthModal(false)} initialTab={authTab} />
      <ConfirmDialog
        open={pendingDelete !== null}
        title="Delete this scan record?"
        description={
          <>
            <span className="font-mono text-slate-300">{pendingDelete}</span> will be permanently removed from your history. This cannot be undone.
            {deleteError && <span className="mt-2 block text-rose-300">{deleteError}</span>}
          </>
        }
        loading={deleting}
        onConfirm={confirmDelete}
        onCancel={() => setPendingDelete(null)}
      />
    </div>
  );
};

const App: React.FC = () => (
  <MotionConfig reducedMotion="user">
    <AuthProvider>
      <AppShell />
    </AuthProvider>
  </MotionConfig>
);

export default App;
