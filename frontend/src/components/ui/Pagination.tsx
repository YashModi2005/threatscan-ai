import React from 'react';
import { ChevronLeft, ChevronRight } from 'lucide-react';
import { Button } from './Button';

interface PaginationProps {
  page: number;
  totalPages: number;
  onChange: (page: number) => void;
  summary?: React.ReactNode;
}

export const Pagination: React.FC<PaginationProps> = ({ page, totalPages, onChange, summary }) => (
  <div className="flex flex-col items-center justify-between gap-3 text-[13px] text-slate-400 sm:flex-row">
    <span>{summary}</span>
    <div className="flex items-center gap-2">
      <Button variant="secondary" size="sm" icon={ChevronLeft} disabled={page <= 1} onClick={() => onChange(page - 1)} aria-label="Previous page">
        <span className="hidden sm:inline">Prev</span>
      </Button>
      <span className="min-w-20 text-center font-mono text-xs text-slate-300">
        {page} / {Math.max(1, totalPages)}
      </span>
      <Button variant="secondary" size="sm" iconRight={ChevronRight} disabled={page >= totalPages} onClick={() => onChange(page + 1)} aria-label="Next page">
        <span className="hidden sm:inline">Next</span>
      </Button>
    </div>
  </div>
);
