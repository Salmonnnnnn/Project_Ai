import { useEffect, useState } from 'react'
import { BIRTHDAY } from '../content'

export type BirthdayPhase = 'before' | 'today' | 'after'

export interface BirthdayStatus {
  phase: BirthdayPhase
  /** Milliseconds remaining until the birthday moment (0 when reached). */
  remainingMs: number
  days: number
  hours: number
  minutes: number
  seconds: number
  /** Human-readable current date in Bangkok, e.g. "Friday 25 December 2026". */
  bangkokToday: string
}

const DAY_MS = 24 * 60 * 60 * 1000
const START = BIRTHDAY.utcMs // 2026-12-26T00:00:00+07:00
const END = START + DAY_MS // end of 26 Dec in Bangkok

/**
 * Optional testing override: `?now=2026-12-26T09:00:00+07:00`.
 * The clock keeps ticking from the overridden instant.
 */
function readOffset(): number {
  if (typeof window === 'undefined') return 0
  try {
    const raw = new URLSearchParams(window.location.search).get('now')
    if (!raw) return 0
    const parsed = Date.parse(raw)
    if (Number.isNaN(parsed)) return 0
    return parsed - Date.now()
  } catch {
    return 0
  }
}

const OFFSET = readOffset()

export function nowMs(): number {
  return Date.now() + OFFSET
}

const bangkokFormatter = new Intl.DateTimeFormat('en-GB', {
  timeZone: BIRTHDAY.timeZone,
  weekday: 'long',
  day: 'numeric',
  month: 'long',
  year: 'numeric',
})

export function computeStatus(now: number): BirthdayStatus {
  const phase: BirthdayPhase = now < START ? 'before' : now < END ? 'today' : 'after'
  const remainingMs = Math.max(0, START - now)
  const totalSeconds = Math.floor(remainingMs / 1000)
  return {
    phase,
    remainingMs,
    days: Math.floor(totalSeconds / 86400),
    hours: Math.floor((totalSeconds % 86400) / 3600),
    minutes: Math.floor((totalSeconds % 3600) / 60),
    seconds: totalSeconds % 60,
    bangkokToday: bangkokFormatter.format(new Date(now)),
  }
}

/** Live birthday status, re-computed every second (aligned to the second). */
export function useBirthdayStatus(): BirthdayStatus {
  const [status, setStatus] = useState<BirthdayStatus>(() => computeStatus(nowMs()))

  useEffect(() => {
    let timeout: number | undefined
    const tick = () => {
      const now = nowMs()
      setStatus(computeStatus(now))
      // schedule for the next whole second so the display never skips
      timeout = window.setTimeout(tick, 1000 - (now % 1000) + 5)
    }
    tick()
    return () => window.clearTimeout(timeout)
  }, [])

  return status
}
