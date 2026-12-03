import React from 'react';
import { motion } from 'framer-motion';
import type { LucideIcon } from 'lucide-react';
import { fadeUp } from '../../lib/motion';

interface PageHeaderProps {
  eyebrow?: string;
  icon?: LucideIcon;
  title: React.ReactNode;
  description?: React.ReactNode;
  actions?: React.ReactNode;
}

export const PageHeader: React.FC<PageHeaderProps> = ({ eyebrow, icon: Icon, title, description, actions }) => (
  <motion.header variants={fadeUp} className="flex flex-col gap-4 md:flex-row md:items-end md:justify-between">
    <div className="min-w-0 space-y-2">
      {eyebrow && (
        <p className="eyebrow flex items-center gap-2">
          {Icon && <Icon className="size-3.5" />}
          {eyebrow}
        </p>
      )}
      <h1 className="text-2xl font-semibold sm:text-[28px]">{title}</h1>
      {description && <p className="max-w-2xl text-sm leading-relaxed text-slate-400">{description}</p>}
    </div>
    {actions && <div className="flex shrink-0 flex-wrap items-center gap-2">{actions}</div>}
  </motion.header>
);
