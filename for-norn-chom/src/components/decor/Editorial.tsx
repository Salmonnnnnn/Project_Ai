import { motion, useReducedMotion, type HTMLMotionProps } from 'motion/react'
import type { ReactNode } from 'react'

/** Editorial small-caps label, e.g. "N° 02 — The Celebration", flanked by hairlines. */
export function SectionLabel({ children, className = '' }: { children: ReactNode; className?: string }) {
  return (
    <div className={`flex items-center justify-center gap-3 ${className}`}>
      <span className="hairline w-10 sm:w-16" />
      <span className="eyebrow whitespace-nowrap" lang="en">
        {children}
      </span>
      <span className="hairline w-10 sm:w-16" />
    </div>
  )
}

type LuxButtonProps = HTMLMotionProps<'button'> & {
  variant?: 'default' | 'solid' | 'ghost'
  children: ReactNode
}

/** Premium pill button with hover lift + press feedback (motion). */
export function LuxButton({ variant = 'default', className = '', children, type = 'button', ...rest }: LuxButtonProps) {
  const reduce = useReducedMotion()
  const v = variant === 'solid' ? 'lux-button--solid' : variant === 'ghost' ? 'lux-button--ghost' : ''
  return (
    <motion.button
      type={type}
      className={`lux-button ${v} ${className}`}
      whileHover={reduce ? undefined : { y: -2, scale: 1.02 }}
      whileTap={{ scale: 0.97 }}
      transition={{ type: 'spring', stiffness: 400, damping: 26 }}
      {...rest}
    >
      {children}
    </motion.button>
  )
}

/** Scroll-reveal wrapper: fades/slides in once when scrolled into view. */
export function Reveal({
  children,
  delay = 0,
  className = '',
  y = 24,
}: {
  children: ReactNode
  delay?: number
  className?: string
  y?: number
}) {
  const reduce = useReducedMotion()
  return (
    <motion.div
      className={className}
      initial={{ opacity: 0, y: reduce ? 0 : y }}
      whileInView={{ opacity: 1, y: 0 }}
      viewport={{ once: true, amount: 0.25 }}
      transition={{ duration: reduce ? 0.3 : 0.9, delay, ease: [0.22, 1, 0.36, 1] }}
    >
      {children}
    </motion.div>
  )
}
