import React, { useId, useState } from 'react';
import { Eye, EyeOff, type LucideIcon } from 'lucide-react';
import { cn } from '../../lib/ui';

interface FieldShellProps {
  label?: string;
  hint?: React.ReactNode;
  error?: string;
  id: string;
  aside?: React.ReactNode;
  children: React.ReactNode;
}

const FieldShell: React.FC<FieldShellProps> = ({ label, hint, error, id, aside, children }) => (
  <div className="space-y-1.5">
    {(label || aside) && (
      <div className="flex items-center justify-between gap-2">
        {label && <label htmlFor={id} className="text-[13px] font-medium text-slate-300">{label}</label>}
        {aside}
      </div>
    )}
    {children}
    {error ? <p className="text-xs text-rose-300">{error}</p> : hint && <p className="text-xs text-slate-500">{hint}</p>}
  </div>
);

interface InputFieldProps extends React.InputHTMLAttributes<HTMLInputElement> {
  label?: string;
  icon?: LucideIcon;
  hint?: React.ReactNode;
  error?: string;
  aside?: React.ReactNode;
}

/** Text input with optional leading icon; `type="password"` gets a visibility toggle. */
export const InputField: React.FC<InputFieldProps> = ({ label, icon: Icon, hint, error, aside, className, type = 'text', id, ...rest }) => {
  const autoId = useId();
  const fieldId = id ?? autoId;
  const [reveal, setReveal] = useState(false);
  const isPassword = type === 'password';
  return (
    <FieldShell label={label} hint={hint} error={error} id={fieldId} aside={aside}>
      <div className="group/field relative">
        {Icon && <Icon className="pointer-events-none absolute left-3.5 top-1/2 size-4 -translate-y-1/2 text-slate-500 transition-colors group-focus-within/field:text-sky-300" />}
        <input
          id={fieldId}
          type={isPassword && reveal ? 'text' : type}
          aria-invalid={!!error}
          className={cn('field h-11 px-3.5', Icon && 'pl-10', isPassword && 'pr-11', error && 'border-rose-500/50', className)}
          {...rest}
        />
        {isPassword && (
          <button
            type="button"
            onClick={() => setReveal((r) => !r)}
            aria-label={reveal ? 'Hide password' : 'Show password'}
            className="absolute right-2 top-1/2 -translate-y-1/2 rounded-md p-1.5 text-slate-500 transition hover:bg-white/5 hover:text-slate-200"
          >
            {reveal ? <EyeOff className="size-4" /> : <Eye className="size-4" />}
          </button>
        )}
      </div>
    </FieldShell>
  );
};

interface TextAreaFieldProps extends React.TextareaHTMLAttributes<HTMLTextAreaElement> {
  label?: string;
  hint?: React.ReactNode;
  error?: string;
  aside?: React.ReactNode;
}

export const TextAreaField: React.FC<TextAreaFieldProps> = ({ label, hint, error, aside, className, id, ...rest }) => {
  const autoId = useId();
  const fieldId = id ?? autoId;
  return (
    <FieldShell label={label} hint={hint} error={error} id={fieldId} aside={aside}>
      <textarea id={fieldId} className={cn('field resize-y px-4 py-3 leading-relaxed', className)} {...rest} />
    </FieldShell>
  );
};
