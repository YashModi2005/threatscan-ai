import React, { useEffect, useRef } from 'react';
import { animate, useReducedMotion } from 'framer-motion';

interface AnimatedNumberProps {
  value: number;
  decimals?: number;
  suffix?: string;
  prefix?: string;
  className?: string;
}

const format = (n: number, decimals: number, prefix: string, suffix: string) =>
  `${prefix}${n.toLocaleString(undefined, { minimumFractionDigits: decimals, maximumFractionDigits: decimals })}${suffix}`;

/** Counts up from the previous value; writes to the DOM directly so React doesn't re-render per frame. */
export const AnimatedNumber: React.FC<AnimatedNumberProps> = ({ value, decimals = 0, suffix = '', prefix = '', className }) => {
  const ref = useRef<HTMLSpanElement>(null);
  const from = useRef(0);
  const reduce = useReducedMotion();

  useEffect(() => {
    const el = ref.current;
    if (!el) return;
    const start = from.current;
    from.current = value;
    if (reduce) {
      el.textContent = format(value, decimals, prefix, suffix);
      return;
    }
    const controls = animate(start, value, {
      duration: 1,
      ease: [0.16, 1, 0.3, 1],
      onUpdate: (v) => { el.textContent = format(v, decimals, prefix, suffix); },
    });
    return () => controls.stop();
  }, [value, decimals, suffix, prefix, reduce]);

  return <span ref={ref} className={className}>{format(0, decimals, prefix, suffix)}</span>;
};
