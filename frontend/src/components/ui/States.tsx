import React from 'react';
import { AnimatePresence, motion } from 'framer-motion';
import { AlertCircle, CheckCircle2, Info, Loader2, X, type LucideIcon } from 'lucide-react';
import { cn } from '../../lib/ui';

export const LoadingState: React.FC<{ label?: string; className?: string }> = ({ label = 'Loading…', className }) => (
  <div role="status" className={cn('flex flex-col items-center justify-center gap-3 py-16 text-sm text-slate-400', className)}>
    <span className="relative flex size-10 items-center justify-center">
      <span className="absolute inset-0 rounded-full border-2 border-sky-400/15" />
      <Loader2 className="size-10 animate-spin text-sky-400" strokeWidth={1.5} />
    </span>
    {label}
  </div>
);

interface EmptyStateProps {
  icon: LucideIcon;
  title: string;
  description?: string;
  action?: React.ReactNode;
  className?: string;
}

export const EmptyState: React.FC<EmptyStateProps> = ({ icon: Icon, title, description, action, className }) => (
  <div className={cn('flex flex-col items-center justify-center gap-3 px-6 py-14 text-center', className)}>
    <span className="flex size-12 items-center justify-center rounded-2xl border border-line bg-white/[0.03] text-slate-500">
      <Icon className="size-6" />
    </span>
    <div className="space-y-1">
      <p className="text-sm font-medium text-slate-200">{title}</p>
      {description && <p className="mx-auto max-w-sm text-[13px] text-slate-500">{description}</p>}
    </div>
    {action}
  </div>
);

type AlertTone = 'error' | 'success' | 'info';
const alertTones: Record<AlertTone, { cls: string; icon: LucideIcon }> = {
  error: { cls: 'border-rose-500/30 bg-rose-500/10 text-rose-200', icon: AlertCircle },
  success: { cls: 'border-emerald-500/30 bg-emerald-500/10 text-emerald-200', icon: CheckCircle2 },
  info: { cls: 'border-sky-500/30 bg-sky-500/10 text-sky-200', icon: Info },
};

interface AlertProps {
  tone?: AlertTone;
  title?: string;
  children?: React.ReactNode;
  onDismiss?: () => void;
  action?: React.ReactNode;
  className?: string;
}

export const Alert: React.FC<AlertProps> = ({ tone = 'error', title, children, onDismiss, action, className }) => {
  const { cls, icon: Icon } = alertTones[tone];
  return (
    <motion.div
      role={tone === 'error' ? 'alert' : 'status'}
      initial={{ opacity: 0, y: -6 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: -6 }}
      className={cn('flex items-start gap-3 rounded-xl border p-3.5 text-[13px]', cls, className)}
    >
      <Icon className="mt-0.5 size-4 shrink-0" />
      <div className="min-w-0 flex-1">
        {title && <p className="font-medium">{title}</p>}
        {children && <div className={cn('break-words', title && 'mt-0.5 opacity-90')}>{children}</div>}
      </div>
      {action}
      {onDismiss && (
        <button onClick={onDismiss} aria-label="Dismiss" className="rounded-md p-0.5 opacity-70 transition hover:bg-white/10 hover:opacity-100">
          <X className="size-4" />
        </button>
      )}
    </motion.div>
  );
};

/** Alert slot that animates in/out when its message changes. */
export const AlertSlot: React.FC<Omit<AlertProps, 'children'> & { message: string | null }> = ({ message, ...rest }) => (
  <AnimatePresence mode="wait">{message && <Alert key={message} {...rest}>{message}</Alert>}</AnimatePresence>
);
