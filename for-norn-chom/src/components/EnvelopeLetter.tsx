import { useCallback, useEffect, useRef, useState } from 'react'
import { createPortal } from 'react-dom'
import { AnimatePresence, motion, useReducedMotion } from 'motion/react'
import { Mail, X } from 'lucide-react'
import { content } from '../content'
import { useSvgId } from '../hooks/useSvgId'
import { FloatingParticles } from './FloatingParticles'
import { LuxButton, Reveal, SectionLabel } from './decor/Editorial'
import { Rose } from './decor/Rose'
import { Sparkle } from './decor/Sparkle'

type Phase = 'closed' | 'breaking' | 'opening' | 'sliding' | 'reading' | 'opened'

/** Pink wax seal with an embossed monogram. */
function WaxSealArt() {
  const id = useSvgId('seal')
  return (
    <svg viewBox="0 0 100 100" className="h-full w-full" aria-hidden="true" focusable="false">
      <defs>
        <radialGradient id={`${id}-wax`} cx="0.38" cy="0.32" r="0.75">
          <stop offset="0" stopColor="#F2C1CE" />
          <stop offset="0.5" stopColor="#D9899F" />
          <stop offset="1" stopColor="#B4667E" />
        </radialGradient>
        <radialGradient id={`${id}-inner`} cx="0.6" cy="0.65" r="0.7">
          <stop offset="0" stopColor="#E7A5B7" />
          <stop offset="1" stopColor="#C77890" />
        </radialGradient>
      </defs>
      <path
        d="M50 4 C 60 6 64 2 72 9 C 80 14 88 14 91 25 C 95 34 99 40 95 51 C 93 60 98 68 90 77 C 84 84 82 92 70 94 C 60 96 56 100 46 96 C 36 94 28 97 21 89 C 13 82 6 80 5 68 C 3 58 -1 52 4 42 C 7 33 4 24 13 17 C 21 10 26 6 36 6 C 42 5 45 3 50 4 Z"
        fill={`url(#${id}-wax)`}
      />
      <circle cx="50" cy="50" r="31" fill={`url(#${id}-inner)`} stroke="#A95A73" strokeOpacity="0.45" strokeWidth="1.2" />
      <circle cx="50" cy="50" r="26" fill="none" stroke="#F8D6DF" strokeOpacity="0.55" strokeWidth="0.8" strokeDasharray="1.5 2.5" />
      <text
        x="50"
        y="61"
        textAnchor="middle"
        fontFamily="'Cormorant Garamond', serif"
        fontStyle="italic"
        fontSize="32"
        fill="#9E4F68"
        style={{ paintOrder: 'stroke' }}
        stroke="#F7CBD6"
        strokeWidth="0.8"
      >
        N
      </text>
      <path d="M26 30 C 32 22 42 18 52 19" fill="none" stroke="#fff" strokeOpacity="0.5" strokeWidth="2.2" strokeLinecap="round" />
    </svg>
  )
}

function EnvelopeFront() {
  const id = useSvgId('env')
  return (
    <svg viewBox="0 0 300 200" preserveAspectRatio="none" className="absolute inset-0 h-full w-full" aria-hidden="true" focusable="false">
      <defs>
        <linearGradient id={`${id}-paper`} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#FFF8F0" />
          <stop offset="1" stopColor="#F7EADF" />
        </linearGradient>
        <linearGradient id={`${id}-side`} x1="0" y1="0" x2="1" y2="0">
          <stop offset="0" stopColor="#FBF0E6" />
          <stop offset="1" stopColor="#F4E4D8" />
        </linearGradient>
        <pattern id={`${id}-floral`} width="28" height="28" patternUnits="userSpaceOnUse">
          <g fill="none" stroke="#D7A9B5" strokeOpacity="0.28" strokeWidth="0.6">
            <circle cx="14" cy="14" r="1.6" />
            <path d="M14 12.4 C 13 9.5 15 7.5 14 5.5 M14 15.6 C 15 18.5 13 20.5 14 22.5 M12.4 14 C 9.5 15 7.5 13 5.5 14 M15.6 14 C 18.5 13 20.5 15 22.5 14" />
          </g>
        </pattern>
      </defs>
      {/* side folds */}
      <path d="M0 0 L150 112 L0 200 Z" fill={`url(#${id}-side)`} />
      <path d="M300 0 L150 112 L300 200 Z" fill={`url(#${id}-side)`} />
      {/* bottom fold */}
      <path d="M0 200 L150 96 L300 200 Z" fill={`url(#${id}-paper)`} />
      <path d="M0 0 L150 112 L300 0 L300 200 L0 200 Z" fill={`url(#${id}-floral)`} />
      <path d="M0 200 L150 96 L300 200" fill="none" stroke="#E2CBC0" strokeWidth="0.8" />
      <path d="M0 0 L150 112 L300 0" fill="none" stroke="#EBD9CE" strokeWidth="0.6" />
    </svg>
  )
}

function EnvelopeFlap() {
  const id = useSvgId('flap')
  return (
    <svg viewBox="0 0 300 120" preserveAspectRatio="none" className="h-full w-full" aria-hidden="true" focusable="false">
      <defs>
        <linearGradient id={`${id}-g`} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#FCF1E8" />
          <stop offset="1" stopColor="#F3E1D5" />
        </linearGradient>
      </defs>
      <path d="M0 0 L300 0 L156 114 C 152 117 148 117 144 114 Z" fill={`url(#${id}-g)`} stroke="#E4CFC4" strokeWidth="0.8" />
      <path d="M12 4 L150 108 L288 4" fill="none" stroke="#fff" strokeOpacity="0.6" strokeWidth="1" />
    </svg>
  )
}

function LetterModal({ open, onClose }: { open: boolean; onClose: () => void }) {
  const c = content.letter
  const reduce = useReducedMotion()
  const closeRef = useRef<HTMLButtonElement>(null)
  const dialogRef = useRef<HTMLElement>(null)

  useEffect(() => {
    if (!open) return
    document.documentElement.classList.add('letter-open')
    const t = window.setTimeout(() => closeRef.current?.focus({ preventScroll: true }), 60)
    const onKey = (e: KeyboardEvent) => {
      if (e.key === 'Escape') {
        onClose()
        return
      }
      if (e.key === 'Tab' && dialogRef.current) {
        // keep keyboard focus inside the letter
        const items = Array.from(dialogRef.current.querySelectorAll<HTMLElement>('button, [tabindex="0"]'))
        if (!items.length) return
        const first = items[0]
        const last = items[items.length - 1]
        const active = document.activeElement
        if (e.shiftKey && (active === first || !dialogRef.current.contains(active))) {
          e.preventDefault()
          last.focus()
        } else if (!e.shiftKey && (active === last || !dialogRef.current.contains(active))) {
          e.preventDefault()
          first.focus()
        }
      }
    }
    window.addEventListener('keydown', onKey)
    return () => {
      document.documentElement.classList.remove('letter-open')
      window.clearTimeout(t)
      window.removeEventListener('keydown', onKey)
    }
  }, [open, onClose])

  if (typeof document === 'undefined') return null

  return createPortal(
    <AnimatePresence>
      {open && (
        <motion.div
          key="letter-modal"
          className="fixed inset-0 z-50 flex items-center justify-center p-3 sm:p-6"
          style={{
            paddingTop: 'max(0.75rem, env(safe-area-inset-top))',
            paddingBottom: 'max(0.75rem, env(safe-area-inset-bottom))',
          }}
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 0 }}
          transition={{ duration: 0.4 }}
        >
          <button
            type="button"
            className="absolute inset-0 h-full w-full cursor-default bg-[rgba(247,221,229,0.78)]"
            aria-label={c.close}
            tabIndex={-1}
            onClick={onClose}
          />
          <motion.article
            ref={dialogRef}
            role="dialog"
            aria-modal="true"
            aria-labelledby="letter-heading"
            className="letter-paper relative flex max-h-[min(88svh,860px)] w-full max-w-[640px] flex-col overflow-hidden rounded-[1.25rem] border border-white shadow-[0_40px_80px_-30px_rgba(125,74,93,0.55)]"
            initial={reduce ? { opacity: 0 } : { opacity: 0, y: 60, scale: 0.86, rotateX: 12 }}
            animate={{ opacity: 1, y: 0, scale: 1, rotateX: 0 }}
            exit={reduce ? { opacity: 0 } : { opacity: 0, y: 40, scale: 0.92 }}
            transition={{ duration: reduce ? 0.25 : 0.75, ease: [0.22, 1, 0.36, 1] }}
            style={{ transformPerspective: 1200 }}
          >
            <div className="flex items-center justify-between gap-3 border-b border-rose-dust/25 px-5 py-3 sm:px-8">
              <span id="letter-heading" className="eyebrow" lang="en">
                {c.label}
              </span>
              <button
                ref={closeRef}
                type="button"
                onClick={onClose}
                aria-label={c.close}
                className="-mr-2 inline-flex h-11 w-11 items-center justify-center rounded-full text-rose-text transition-colors hover:bg-pink/70"
              >
                <X size={20} strokeWidth={1.5} aria-hidden="true" />
              </button>
            </div>
            <div
              className="scroll-soft relative flex-1 overflow-y-auto px-6 pt-6 pb-10 sm:px-12 sm:pt-8"
              tabIndex={0}
              aria-label="Letter text"
            >
              <Rose tone="blush" size={64} className="pointer-events-none absolute top-3 right-3 opacity-70" rotate={20} />
              <p className="letter-body pr-10 sm:pr-14" lang="th">
                {c.body}
              </p>
              <div className="mt-8 flex justify-center">
                <Sparkle size={14} color="#D7A9B5" />
              </div>
            </div>
          </motion.article>
        </motion.div>
      )}
    </AnimatePresence>,
    document.body,
  )
}

/** PAGE 05 — an envelope with a wax seal; the letter slides out into a readable card. */
export function EnvelopeLetter() {
  const c = content.letter
  const reduce = useReducedMotion()
  const [phase, setPhase] = useState<Phase>('closed')
  const openerRef = useRef<HTMLButtonElement>(null)

  // phase timeline
  useEffect(() => {
    const next: Partial<Record<Phase, [Phase, number]>> = {
      breaking: ['opening', reduce ? 150 : 650],
      opening: ['sliding', reduce ? 150 : 800],
      sliding: ['reading', reduce ? 150 : 950],
    }
    const step = next[phase]
    if (!step) return
    const t = window.setTimeout(() => setPhase(step[0]), step[1])
    return () => window.clearTimeout(t)
  }, [phase, reduce])

  const begin = () => {
    if (phase === 'closed') setPhase('breaking')
    else if (phase === 'opened') setPhase('reading')
  }

  const close = useCallback(() => {
    setPhase('opened')
    window.setTimeout(() => openerRef.current?.focus({ preventScroll: true }), 50)
  }, [])

  const sealBroken = phase !== 'closed'
  const flapOpen = phase === 'opening' || phase === 'sliding' || phase === 'reading' || phase === 'opened'
  const letterOut = phase === 'sliding' || phase === 'reading' || phase === 'opened'
  const busy = phase === 'breaking' || phase === 'opening' || phase === 'sliding'
  const ease = [0.22, 1, 0.36, 1] as const

  return (
    <section
      id="letter"
      aria-labelledby="letter-title"
      className="min-h-screen-safe relative isolate flex flex-col items-center justify-center overflow-hidden px-5 py-20 text-center sm:px-8"
      style={{ background: 'linear-gradient(180deg, #FFF9F4 0%, #FCEEF0 60%, #F7DDE5 100%)' }}
    >
      <div className="floral-pattern pointer-events-none absolute inset-0 -z-10 opacity-60" aria-hidden="true" />
      <FloatingParticles kinds={['heart', 'petal']} count={10} />

      <Reveal>
        <SectionLabel>{c.label}</SectionLabel>
      </Reveal>
      <Reveal delay={0.1}>
        <h2 id="letter-title" lang="en" className="display mt-6 text-[clamp(2.2rem,1.3rem+4vw,4.2rem)] italic">
          {c.title}
        </h2>
      </Reveal>

      {/* top margin leaves room for the opened flap and the sliding letter */}
      <div className="w-full max-w-[min(520px,88vw)]" style={{ marginTop: 'calc(min(520px, 88vw) * 0.44)' }}>
      <Reveal delay={0.2} className="w-full">
        <div className="relative w-full" style={{ aspectRatio: '3 / 2', perspective: '1400px' }}>
          {/* back / inside of envelope */}
          <div
            className="absolute inset-0 rounded-[10px] shadow-[0_30px_60px_-28px_rgba(125,74,93,0.55)]"
            style={{ background: 'linear-gradient(180deg, #EFCFD8 0%, #F7DDE5 100%)', zIndex: 0 }}
          />

          {/* the letter */}
          <motion.div
            className="letter-paper absolute right-[7%] left-[7%] rounded-md border border-white/80 px-4 pt-4 text-left shadow-[0_8px_24px_-12px_rgba(125,74,93,0.4)]"
            style={{ top: '6%', bottom: '6%', zIndex: 10 }}
            initial={false}
            animate={{ y: letterOut ? (reduce ? '-30%' : '-58%') : '0%' }}
            transition={{ duration: reduce ? 0.2 : 0.9, ease }}
          >
            <p className="font-hand text-[clamp(0.95rem,0.8rem+0.8vw,1.3rem)] text-rose-deep" lang="th">
              {c.body.split('\n')[0]}
            </p>
            <div className="mt-2 space-y-2" aria-hidden="true">
              <div className="h-px w-[85%] bg-rose-dust/30" />
              <div className="h-px w-[70%] bg-rose-dust/30" />
              <div className="h-px w-[78%] bg-rose-dust/30" />
            </div>
          </motion.div>

          {/* front pocket */}
          <div className="absolute inset-0 overflow-hidden rounded-[10px]" style={{ zIndex: 20 }}>
            <EnvelopeFront />
            <div className="absolute inset-x-0 bottom-[9%] flex flex-col items-center">
              <p className="font-hand text-[clamp(1.1rem,0.9rem+1vw,1.6rem)] text-rose-deep" lang="en">
                {c.to}
              </p>
              <p className="mt-0.5 font-serif text-[clamp(0.8rem,0.7rem+0.4vw,1rem)] text-rose-text/80 italic" lang="en">
                {c.note}
              </p>
            </div>
          </div>

          {/* flap */}
          <motion.div
            className="absolute inset-x-0 top-0"
            style={{
              height: '60%',
              transformOrigin: '50% 0%',
              zIndex: letterOut ? 5 : 30,
            }}
            initial={false}
            animate={{ rotateX: flapOpen ? 180 : 0 }}
            transition={{ duration: reduce ? 0.2 : 0.8, ease }}
          >
            <EnvelopeFlap />
          </motion.div>

          {/* wax seal (also a button) */}
          <AnimatePresence>
            {phase === 'closed' || phase === 'breaking' ? (
              <motion.button
                key="seal"
                type="button"
                onClick={begin}
                disabled={sealBroken}
                aria-label="Break the wax seal and open the letter"
                className="absolute left-1/2 h-[clamp(64px,17vw,92px)] w-[clamp(64px,17vw,92px)] -translate-x-1/2 -translate-y-1/2 cursor-pointer rounded-full"
                style={{ top: '58%', zIndex: 40 }}
                whileHover={sealBroken || reduce ? undefined : { scale: 1.06 }}
                whileTap={{ scale: 0.95 }}
                exit={{ opacity: 0, transition: { duration: 0.3 } }}
              >
                <motion.span
                  className="absolute inset-0 block"
                  style={{ clipPath: 'polygon(0 0, 52% 0, 45% 28%, 56% 50%, 44% 72%, 51% 100%, 0 100%)' }}
                  animate={sealBroken && !reduce ? { x: -22, y: 34, rotate: -28, opacity: 0 } : { x: 0, y: 0, rotate: 0, opacity: 1 }}
                  transition={{ duration: 0.6, ease: 'easeIn' }}
                >
                  <WaxSealArt />
                </motion.span>
                <motion.span
                  className="absolute inset-0 block"
                  style={{ clipPath: 'polygon(52% 0, 100% 0, 100% 100%, 51% 100%, 44% 72%, 56% 50%, 45% 28%)' }}
                  animate={sealBroken && !reduce ? { x: 22, y: 30, rotate: 24, opacity: 0 } : { x: 0, y: 0, rotate: 0, opacity: 1 }}
                  transition={{ duration: 0.6, ease: 'easeIn' }}
                >
                  <WaxSealArt />
                </motion.span>
              </motion.button>
            ) : null}
          </AnimatePresence>
        </div>
      </Reveal>
      </div>

      <div className="mt-10 flex min-h-[60px] items-center justify-center">
        <LuxButton ref={openerRef} variant={phase === 'opened' ? 'default' : 'solid'} onClick={begin} disabled={busy || phase === 'reading'}>
          <Mail size={16} strokeWidth={1.5} aria-hidden="true" />
          <span lang="en">{phase === 'opened' ? c.reread : c.open}</span>
        </LuxButton>
      </div>

      <LetterModal open={phase === 'reading'} onClose={close} />
    </section>
  )
}
