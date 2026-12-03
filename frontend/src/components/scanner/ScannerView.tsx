import React from 'react';
import { AnimatePresence, motion } from 'framer-motion';
import { ArrowLeft, ScanLine } from 'lucide-react';
import type { ChannelType, ScanResponse, ScanSummaryItem } from '../../types/scan';
import type { api } from '../../services/api';
import { stagger } from '../../lib/motion';
import { ScanComposer } from '../ScanComposer';
import { StagedVerdictReveal } from '../StagedVerdictReveal';
import { HistoryRail } from '../HistoryRail';
import { ScanProgress } from './ScanProgress';
import { PageHeader } from '../ui/PageHeader';
import { Alert, LoadingState } from '../ui/States';
import { Button } from '../ui/Button';

interface ScannerViewProps {
  scans: ScanSummaryItem[];
  activeScan: ScanResponse | null;
  activeScanId: string | null;
  scanning: boolean;
  scanningChannel: ChannelType;
  scanError: string | null;
  showComposer: boolean;
  onSubmit: (channel: ChannelType, content?: string, file?: File, meta?: Parameters<typeof api.submitScan>[3]) => void;
  onSelectScan: (id: string) => void;
  onNewScan: () => void;
  onDeleteScan: (id: string) => void;
  onDismissError: () => void;
}

export const ScannerView: React.FC<ScannerViewProps> = ({
  scans, activeScan, activeScanId, scanning, scanningChannel, scanError, showComposer,
  onSubmit, onSelectScan, onNewScan, onDeleteScan, onDismissError,
}) => {
  const loadingDetails = !scanning && !activeScan && !scanError && !showComposer && !!activeScanId;
  const stage = scanning ? 'scanning' : activeScan ? `result-${activeScan.id}` : loadingDetails ? 'loading' : 'composer';

  return (
    <div className="grid gap-6 xl:grid-cols-[minmax(0,1fr)_300px]">
      <motion.div variants={stagger} initial="hidden" animate="show" className="min-w-0 space-y-6">
        {activeScan && !scanning ? (
          <Button variant="ghost" size="sm" icon={ArrowLeft} onClick={onNewScan} className="-ml-2">New scan</Button>
        ) : (
          <PageHeader
            eyebrow="Threat scanner"
            icon={ScanLine}
            title="Analyze a suspicious message"
            description="Choose the channel it arrived on, paste or upload the content, and the engine returns a risk score with the evidence behind it."
          />
        )}

        <AnimatePresence>
          {scanError && <Alert title="Scan could not be completed" onDismiss={onDismissError}>{scanError}</Alert>}
        </AnimatePresence>

        <AnimatePresence mode="wait">
          <motion.div key={stage} initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0, y: -6 }} transition={{ duration: 0.25 }}>
            {stage === 'scanning' && <ScanProgress channel={scanningChannel} />}
            {stage === 'loading' && <div className="panel"><LoadingState label="Loading scan report…" /></div>}
            {stage === 'composer' && <ScanComposer onScanSubmit={onSubmit} loading={scanning} />}
            {activeScan && !scanning && <StagedVerdictReveal scan={activeScan} />}
          </motion.div>
        </AnimatePresence>
      </motion.div>

      <div className="hidden xl:block">
        <HistoryRail scans={scans} activeScanId={activeScanId} onSelectScan={onSelectScan} onDeleteScan={onDeleteScan} />
      </div>
    </div>
  );
};
