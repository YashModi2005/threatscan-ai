import type { Transition, Variants } from 'framer-motion';

export const ease: Transition['ease'] = [0.16, 1, 0.3, 1];

/** Parent: reveals children one after another. */
export const stagger: Variants = {
  hidden: {},
  show: { transition: { staggerChildren: 0.06, delayChildren: 0.02 } },
};

/** Child: fade in with a slight rise. */
export const fadeUp: Variants = {
  hidden: { opacity: 0, y: 12 },
  show: { opacity: 1, y: 0, transition: { duration: 0.45, ease } },
};

/** Keyed panel swap (tabs). Uses variant labels so `fadeUp` children mounted on a swap still receive `show`. */
export const panelSwap = {
  initial: 'hidden',
  animate: 'show',
  exit: 'exit',
  variants: {
    hidden: { opacity: 0, y: 8 },
    show: { opacity: 1, y: 0, transition: { duration: 0.22, staggerChildren: 0.05 } },
    exit: { opacity: 0, y: -6, transition: { duration: 0.15 } },
  } satisfies Variants,
};
export const pageTransition = {
  initial: { opacity: 0, y: 8 },
  animate: { opacity: 1, y: 0, transition: { duration: 0.35, ease } },
  exit: { opacity: 0, y: -4, transition: { duration: 0.15 } },
};
