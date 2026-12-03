import React from 'react';
import { motion } from 'framer-motion';
import { cn } from '../../lib/ui';
import { fadeUp, stagger } from '../../lib/motion';

export interface Column<T> {
  key: string;
  header: React.ReactNode;
  render: (row: T) => React.ReactNode;
  className?: string;
  align?: 'left' | 'right';
  /** Leave out of the stacked mobile card (e.g. already shown in its title). */
  hideOnMobile?: boolean;
}

interface DataTableProps<T> {
  rows: T[];
  columns: Column<T>[];
  rowKey: (row: T) => string;
  onRowClick?: (row: T) => void;
  empty?: React.ReactNode;
  /** Top line of each mobile card. */
  mobileTitle?: (row: T) => React.ReactNode;
}

/** Table on md+ screens, stacked cards below md so nothing scrolls sideways on phones. */
export function DataTable<T>({ rows, columns, rowKey, onRowClick, empty, mobileTitle }: DataTableProps<T>) {
  if (rows.length === 0) return <>{empty}</>;
  const clickable = !!onRowClick;
  const keyHandler = (row: T) => (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); onRowClick?.(row); }
  };

  return (
    <>
      <div className="hidden overflow-x-auto md:block">
        <table className="w-full text-left text-[13px]">
          <thead>
            <tr className="border-b border-line">
              {columns.map((c) => (
                <th key={c.key} className={cn('px-4 py-3 font-mono text-[11px] font-medium uppercase tracking-wider text-slate-500', c.align === 'right' && 'text-right')}>
                  {c.header}
                </th>
              ))}
            </tr>
          </thead>
          <motion.tbody variants={stagger} initial="hidden" animate="show">
            {rows.map((row) => (
              <motion.tr
                key={rowKey(row)}
                variants={fadeUp}
                onClick={clickable ? () => onRowClick(row) : undefined}
                onKeyDown={clickable ? keyHandler(row) : undefined}
                tabIndex={clickable ? 0 : undefined}
                className={cn(
                  'group border-b border-line/60 transition-colors last:border-0',
                  clickable && 'cursor-pointer hover:bg-sky-400/[0.04] focus-visible:bg-sky-400/[0.06]',
                )}
              >
                {columns.map((c, i) => (
                  <td
                    key={c.key}
                    className={cn(
                      'px-4 py-3.5 align-middle text-slate-300',
                      c.align === 'right' && 'text-right',
                      i === 0 && clickable && 'relative before:absolute before:inset-y-2 before:left-0 before:w-0.5 before:rounded-full before:bg-sky-400 before:opacity-0 before:transition-opacity group-hover:before:opacity-100',
                      c.className,
                    )}
                  >
                    {c.render(row)}
                  </td>
                ))}
              </motion.tr>
            ))}
          </motion.tbody>
        </table>
      </div>

      <motion.ul variants={stagger} initial="hidden" animate="show" className="space-y-2.5 md:hidden">
        {rows.map((row) => (
          <motion.li
            key={rowKey(row)}
            variants={fadeUp}
            onClick={clickable ? () => onRowClick(row) : undefined}
            onKeyDown={clickable ? keyHandler(row) : undefined}
            tabIndex={clickable ? 0 : undefined}
            className={cn('rounded-xl border border-line bg-white/[0.02] p-4', clickable && 'cursor-pointer active:bg-white/[0.05]')}
          >
            {mobileTitle && <div className="mb-3">{mobileTitle(row)}</div>}
            <dl className="grid grid-cols-2 gap-x-4 gap-y-2.5">
              {columns.filter((c) => !c.hideOnMobile).map((c) => (
                <div key={c.key} className={cn('min-w-0', c.align === 'right' && 'col-span-2')}>
                  {c.header && <dt className="mb-0.5 font-mono text-[10px] uppercase tracking-wider text-slate-500">{c.header}</dt>}
                  <dd className="min-w-0 text-[13px] text-slate-300">{c.render(row)}</dd>
                </div>
              ))}
            </dl>
          </motion.li>
        ))}
      </motion.ul>
    </>
  );
}
