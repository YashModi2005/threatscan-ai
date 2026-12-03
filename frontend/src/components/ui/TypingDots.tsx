import React from 'react';
import { motion } from 'framer-motion';

export const TypingDots: React.FC<{ label?: string }> = ({ label }) => (
  <div className="flex w-fit items-center gap-3 rounded-2xl rounded-bl-md border border-line bg-white/[0.03] px-4 py-3" role="status">
    <span className="flex gap-1">
      {[0, 1, 2].map((i) => (
        <motion.span
          key={i}
          className="size-1.5 rounded-full bg-sky-300"
          animate={{ y: [0, -4, 0], opacity: [0.4, 1, 0.4] }}
          transition={{ duration: 0.9, repeat: Infinity, delay: i * 0.15, ease: 'easeInOut' }}
        />
      ))}
    </span>
    {label && <span className="text-xs text-slate-400">{label}</span>}
  </div>
);
