import { AnimatePresence, motion, useReducedMotion } from 'motion/react'
import { content } from '../content'
import { useBirthdayStatus } from '../hooks/useBirthdayStatus'
import { Sparkle } from './decor/Sparkle'

const pad = (n: number) => String(n).padStart(2, '0')

function Unit({ value, label, reduce }: { value: string; label: string; reduce: boolean }) {
  return (
    <div className="flex min-w-0 flex-1 flex-col items-center px-1 sm:px-3">
      <div className="relative h-[1.05em] overflow-hidden font-serif text-[clamp(2rem,1.4rem+3vw,3.4rem)] leading-none tabular-nums text-rose-text">
        <AnimatePresence mode="popLayout" initial={false}>
          <motion.span
            key={value}
            className="block"
            initial={reduce ? { opacity: 0 } : { y: '-60%', opacity: 0 }}
            animate={reduce ? { opacity: 1 } : { y: '0%', opacity: 1 }}
            exit={reduce ? { opacity: 0 } : { y: '60%', opacity: 0 }}
            transition={{ duration: 0.45, ease: [0.22, 1, 0.36, 1] }}
          >
            {value}
          </motion.span>
        </AnimatePresence>
      </div>
      <span className="eyebrow mt-2 text-[0.58rem] tracking-[0.26em]">{label}</span>
    </div>
  )
}

/** Live countdown to 26 Dec 2026 (Asia/Bangkok) → celebration state on/after the day. */
export function Countdown() {
  const s = useBirthdayStatus()
  const reduce = !!useReducedMotion()
  const c = content.countdown

  return (
    <div
      className="glass mx-auto w-full max-w-md rounded-[1.75rem] px-4 py-5 sm:px-6"
      role="timer"
      aria-live="off"
      aria-label={
        s.phase === 'before'
          ? `${s.days} days ${s.hours} hours ${s.minutes} minutes until the birthday`
          : s.phase === 'today'
            ? c.todayTitle
            : `${c.afterTitle} ${c.afterSub}`
      }
    >
      <div className="mb-3 flex items-center justify-center gap-3">
        <span className="hairline w-8" />
        <span className="eyebrow">{s.phase === 'before' ? c.before : c.label}</span>
        <span className="hairline w-8" />
      </div>

      {s.phase === 'before' ? (
        <div className="flex items-start justify-between divide-x divide-rose-dust/30" aria-hidden="true">
          <Unit value={String(s.days)} label={c.units.days} reduce={reduce} />
          <Unit value={pad(s.hours)} label={c.units.hours} reduce={reduce} />
          <Unit value={pad(s.minutes)} label={c.units.minutes} reduce={reduce} />
          <Unit value={pad(s.seconds)} label={c.units.seconds} reduce={reduce} />
        </div>
      ) : (
        <div className="flex flex-col items-center text-center">
          <div className="flex items-center gap-2">
            <Sparkle size={14} color="#EBCB9F" />
            <p className="font-serif text-[clamp(1.7rem,1.3rem+2vw,2.4rem)] italic leading-tight text-rose-text">
              {s.phase === 'today' ? c.todayTitle : c.afterTitle}
            </p>
            <Sparkle size={14} color="#EBCB9F" />
          </div>
          <p className="thai mt-1 text-sm text-rose-text/80" lang={s.phase === 'today' ? 'th' : 'en'}>
            {s.phase === 'today' ? c.todaySub : c.afterSub}
          </p>
        </div>
      )}

      <p className="mt-4 text-center text-[0.62rem] uppercase tracking-[0.24em] text-rose-dust" lang="en">
        {c.bangkokPrefix} · {s.bangkokToday}
      </p>
    </div>
  )
}
