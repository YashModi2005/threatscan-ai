import React from 'react';
import { Loader2, type LucideIcon } from 'lucide-react';
import { cn } from '../../lib/ui';

type Variant = 'primary' | 'secondary' | 'ghost' | 'danger' | 'outline';
type Size = 'sm' | 'md' | 'lg';

export interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: Variant;
  size?: Size;
  loading?: boolean;
  icon?: LucideIcon;
  iconRight?: LucideIcon;
}

const variants: Record<Variant, string> = {
  primary:
    'bg-gradient-to-b from-sky-400 to-sky-600 text-ink-950 font-semibold shadow-[0_8px_24px_-10px_rgb(56_189_248/0.8)] hover:shadow-[0_10px_30px_-8px_rgb(56_189_248/0.9)] hover:brightness-110',
  secondary: 'bg-white/[0.06] text-slate-100 border border-line-strong hover:bg-white/[0.1] hover:border-slate-400/40',
  outline: 'bg-transparent text-sky-300 border border-sky-400/40 hover:bg-sky-400/10 hover:border-sky-300/70',
  ghost: 'bg-transparent text-slate-300 hover:text-white hover:bg-white/[0.06]',
  danger: 'bg-rose-500/15 text-rose-200 border border-rose-500/40 hover:bg-rose-500/25',
};

const sizes: Record<Size, string> = {
  sm: 'h-8 px-3 text-xs gap-1.5 rounded-lg',
  md: 'h-10 px-4 text-sm gap-2 rounded-xl',
  lg: 'h-12 px-6 text-[15px] gap-2.5 rounded-xl',
};

export const Button = React.forwardRef<HTMLButtonElement, ButtonProps>(
  ({ variant = 'primary', size = 'md', loading, icon: Icon, iconRight: IconRight, className, children, disabled, ...rest }, ref) => (
    <button
      ref={ref}
      disabled={disabled || loading}
      className={cn(
        'group/btn relative inline-flex items-center justify-center font-medium whitespace-nowrap select-none',
        'transition-[background-color,border-color,box-shadow,filter,transform] duration-200 active:scale-[0.97]',
        'disabled:opacity-45 disabled:cursor-not-allowed disabled:active:scale-100 disabled:shadow-none disabled:hover:brightness-100',
        variants[variant],
        sizes[size],
        className,
      )}
      {...rest}
    >
      {loading ? <Loader2 className="size-4 animate-spin" /> : Icon && <Icon className="size-4 shrink-0" />}
      {children}
      {IconRight && !loading && (
        <IconRight className="size-4 shrink-0 transition-transform duration-200 group-hover/btn:translate-x-0.5" />
      )}
    </button>
  ),
);
Button.displayName = 'Button';
