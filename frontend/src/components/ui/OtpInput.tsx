import React, { useEffect, useRef } from 'react';
import { cn } from '../../lib/ui';

interface OtpInputProps {
  value: string;
  onChange: (value: string) => void;
  /** Called once all digits are filled. */
  onComplete?: (code: string) => void;
  length?: number;
  disabled?: boolean;
  autoFocus?: boolean;
}

export const OtpInput: React.FC<OtpInputProps> = ({ value, onChange, onComplete, length = 6, disabled, autoFocus }) => {
  const refs = useRef<Array<HTMLInputElement | null>>([]);
  const digits = Array.from({ length }, (_, i) => value[i] ?? '');

  useEffect(() => {
    if (autoFocus) refs.current[0]?.focus();
  }, [autoFocus]);

  const commit = (next: string) => {
    const clean = next.replace(/\D/g, '').slice(0, length);
    onChange(clean);
    if (clean.length === length) onComplete?.(clean);
    refs.current[Math.min(clean.length, length - 1)]?.focus();
  };

  const handleChange = (index: number, raw: string) => {
    const all = raw.replace(/\D/g, '');
    if (all.length >= length) return commit(all); // SMS/one-time-code autofill drops the whole code in one box
    const typed = all.slice(-1); // overtyping a filled box keeps the newest digit
    const arr = [...digits];
    arr[index] = typed;
    const next = arr.join('');
    onChange(next.slice(0, length));
    if (typed && index < length - 1) refs.current[index + 1]?.focus();
    if (arr.every(Boolean)) onComplete?.(arr.join(''));
  };

  return (
    <div className="flex justify-center gap-2 sm:gap-2.5" onPaste={(e) => { e.preventDefault(); commit(e.clipboardData.getData('text')); }}>
      {digits.map((d, i) => (
        <input
          key={i}
          ref={(el) => { refs.current[i] = el; }}
          value={d}
          disabled={disabled}
          inputMode="numeric"
          autoComplete={i === 0 ? 'one-time-code' : 'off'}
          aria-label={`Digit ${i + 1}`}
          maxLength={length}
          onChange={(e) => handleChange(i, e.target.value)}
          onKeyDown={(e) => {
            if (e.key === 'Backspace' && !digits[i] && i > 0) refs.current[i - 1]?.focus();
            if (e.key === 'ArrowLeft' && i > 0) refs.current[i - 1]?.focus();
            if (e.key === 'ArrowRight' && i < length - 1) refs.current[i + 1]?.focus();
          }}
          className={cn(
            'field h-13 w-11 text-center font-mono text-xl font-semibold sm:w-12',
            d && 'border-sky-400/50 bg-sky-400/[0.06]',
          )}
        />
      ))}
    </div>
  );
};
