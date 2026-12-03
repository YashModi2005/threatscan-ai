import React from 'react';
import { cn } from '../../lib/ui';

export const UserAvatar: React.FC<{ name?: string; className?: string }> = ({ name, className }) => (
  <span className={cn('flex size-8 shrink-0 items-center justify-center rounded-lg bg-gradient-to-br from-violet-400/80 to-blue-600/80 text-xs font-semibold text-white', className)}>
    {name?.charAt(0)?.toUpperCase() || 'U'}
  </span>
);
