import { useEffect, useMemo, useRef, useState } from 'react'
import { AnimatePresence, motion, useReducedMotion } from 'motion/react'
import { Gift } from 'lucide-react'
import { content } from '../content'
import { Confetti } from './Confetti'
import { FloatingParticles } from './FloatingParticles'
import { LuxButton, Reveal, SectionLabel } from './decor/Editorial'
import { BowArt } from './decor/Ribbon'
import { Heart, Sparkle } from './decor/Sparkle'
import { useSvgId } from '../hooks/useSvgId'

type Phase = 'closed' | 'opening' | 'opened'

function GiftBoxArt({ phase }: { phase: Phase }) {
  const id = useSvgId('gift')
  const reduce = useReducedMotion()
  const open = phase !== 'closed'
  const ease = [0.22, 1, 0.36, 1] as const

  return (
    <svg viewBox="0 0 320 360" className="h-auto w-full" overflow="visible" role="img" aria-label="A pastel-pink gift box tied with a satin bow">
      <defs>
        <linearGradient id={`${id}-front`} x1="0" y1="0" x2="1" y2="1">
          <stop offset="0" stopColor="#FCE3EA" />
          <stop offset="0.55" stopColor="#F5CCD7" />
          <stop offset="1" stopColor="#E8B3C2" />
        </linearGradient>
        <linearGradient id={`${id}-side`} x1="0" y1="0" x2="1" y2="0">
          <stop offset="0" stopColor="#E3A9B9" />
          <stop offset="1" stopColor="#CF93A5" />
        </linearGradient>
        <linearGradient id={`${id}-top`} x1="0" y1="1" x2="1" y2="0">
          <stop offset="0" stopColor="#FDEAF0" />
          <stop offset="1" stopColor="#FFF6F8" />
        </linearGradient>
        <linearGradient id={`${id}-ribbon`} x1="0" y1="0" x2="1" y2="0">
          <stop offset="0" stopColor="#FFFFFF" />
          <stop offset="0.5" stopColor="#FBF3EE" />
          <stop offset="1" stopColor="#EDDCD6" />
        </linearGradient>
        <linearGradient id={`${id}-ribbonSide`} x1="0" y1="0" x2="1" y2="0">
          <stop offset="0" stopColor="#EADAD5" />
          <stop offset="1" stopColor="#D9C3C0" />
        </linearGradient>
        <linearGradient id={`${id}-inside`} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#B87C90" />
          <stop offset="1" stopColor="#E7B4C2" />
        </linearGradient>
        <linearGradient id={`${id}-beam`} x1="0" y1="1" x2="0" y2="0">
          <stop offset="0" stopColor="#FFF8EC" stopOpacity="0.95" />
          <stop offset="0.6" stopColor="#FFF1F4" stopOpacity="0.35" />
          <stop offset="1" stopColor="#FFFFFF" stopOpacity="0" />
        </linearGradient>
        <radialGradient id={`${id}-shadow`} cx="0.5" cy="0.5" r="0.5">
          <stop offset="0" stopColor="#9B6578" stopOpacity="0.3" />
          <stop offset="1" stopColor="#9B6578" stopOpacity="0" />
        </radialGradient>
        <radialGradient id={`${id}-glowIn`} cx="0.5" cy="0.5" r="0.5">
          <stop offset="0" stopColor="#FFF6E2" stopOpacity="1" />
          <stop offset="1" stopColor="#FFF6E2" stopOpacity="0" />
        </radialGradient>
      </defs>

      {/* floor shadow */}
      <ellipse cx="170" cy="328" rx="140" ry="16" fill={`url(#${id}-shadow)`} />

      {/* light beams from inside */}
      <motion.g
        initial={false}
        animate={open ? { opacity: 1, scaleY: 1 } : { opacity: 0, scaleY: 0 }}
        transition={{ duration: reduce ? 0.3 : 1.2, delay: open && !reduce ? 0.9 : 0, ease }}
        style={{ transformBox: 'fill-box', transformOrigin: '50% 100%' }}
      >
        <g className="beams">
          <polygon points="150,160 182,160 250,-40 190,-60" fill={`url(#${id}-beam)`} />
          <polygon points="140,160 170,160 120,-60 70,-30" fill={`url(#${id}-beam)`} />
          <polygon points="160,160 176,160 168,-80 146,-80" fill={`url(#${id}-beam)`} />
          <polygon points="176,160 196,160 300,10 270,-20" fill={`url(#${id}-beam)`} opacity="0.7" />
          <polygon points="126,160 148,160 30,0 10,30" fill={`url(#${id}-beam)`} opacity="0.7" />
        </g>
        <ellipse cx="166" cy="158" rx="90" ry="34" fill={`url(#${id}-glowIn)`} />
      </motion.g>

      {/* box body */}
      <polygon points="60,170 102,148 272,148 230,170" fill={`url(#${id}-inside)`} />
      <rect x="60" y="170" width="170" height="150" fill={`url(#${id}-front)`} />
      <polygon points="230,170 272,148 272,298 230,320" fill={`url(#${id}-side)`} />
      <rect x="60" y="170" width="170" height="150" fill="none" stroke="#fff" strokeOpacity="0.5" />
      <path d="M70 190 L70 300" stroke="#fff" strokeOpacity="0.55" strokeWidth="4" strokeLinecap="round" />

      {/* ribbon on body (unties when opened) */}
      <motion.g initial={false} animate={{ opacity: open ? 0 : 1 }} transition={{ duration: 0.6, delay: open ? 0.3 : 0 }}>
        <rect x="132" y="170" width="26" height="150" fill={`url(#${id}-ribbon)`} />
        <polygon points="246,161.6 256,156.4 256,306.4 246,311.6" fill={`url(#${id}-ribbonSide)`} />
        <path d="M137 172 L137 318" stroke="#fff" strokeOpacity="0.9" strokeWidth="1.5" />
      </motion.g>

      {/* lid */}
      <motion.g
        initial={false}
        animate={open ? { x: 64, y: -128, rotate: 16 } : { x: 0, y: 0, rotate: 0 }}
        transition={
          reduce
            ? { duration: 0.3 }
            : open
              ? { duration: 1, delay: 0.55, ease }
              : { duration: 0.6, ease }
        }
        style={{ transformBox: 'fill-box', transformOrigin: '50% 50%' }}
      >
        <polygon points="50,136 94,113 284,113 240,136" fill={`url(#${id}-top)`} />
        <rect x="50" y="136" width="190" height="40" fill={`url(#${id}-front)`} />
        <polygon points="240,136 284,113 284,153 240,176" fill={`url(#${id}-side)`} />
        <rect x="50" y="170" width="190" height="6" fill="#9B6578" opacity="0.08" />
        {/* lid ribbons */}
        <rect x="132" y="136" width="26" height="40" fill={`url(#${id}-ribbon)`} />
        <polygon points="132,136 158,136 202,113 176,113" fill={`url(#${id}-ribbon)`} />
        <polygon points="66.7,127.3 256.7,127.3 267.3,121.7 77.3,121.7" fill={`url(#${id}-ribbon)`} />
        <polygon points="256.7,127.3 267.3,121.7 267.3,161.7 256.7,167.3" fill={`url(#${id}-ribbonSide)`} />
        <path d="M54 138 L236 138" stroke="#fff" strokeOpacity="0.8" strokeWidth="1.2" />
      </motion.g>

      {/* bow — unties and falls away */}
      <motion.g
        initial={false}
        animate={
          open
            ? reduce
              ? { opacity: 0 }
              : { y: [0, -16, 230], x: [0, 0, -70], rotate: [0, -8, -70], scale: [1, 1.05, 0.7], opacity: [1, 1, 0] }
            : { y: 0, x: 0, rotate: 0, scale: 1, opacity: 1 }
        }
        transition={open ? { duration: reduce ? 0.3 : 1.1, times: [0, 0.25, 1], ease: 'easeIn' } : { duration: 0.5 }}
        style={{ transformBox: 'fill-box', transformOrigin: '50% 50%' }}
      >
        <g transform="translate(167 118)">
          <BowArt scale={0.92} />
        </g>
      </motion.g>
    </svg>
  )
}

/** PAGE 04 — a luxury gift box that opens with beams, hearts and stars. */
export function GiftBox() {
  const c = content.gift
  const reduce = useReducedMotion()
  const [phase, setPhase] = useState<Phase>('closed')
  const [wobbleKey, setWobbleKey] = useState(0)
  const [confettiKey, setConfettiKey] = useState(0)
  const [origin, setOrigin] = useState({ x: 0.5, y: 0.45 })
  const boxRef = useRef<HTMLDivElement>(null)

  const floaters = useMemo(
    () =>
      Array.from({ length: 14 }, (_, i) => ({
        kind: i % 3 === 0 ? 'star' : 'heart',
        x: (Math.random() - 0.5) * 260,
        y: -(170 + Math.random() * 170),
        size: 12 + Math.random() * 14,
        delay: 1.2 + Math.random() * 1.2,
        dur: 2.8 + Math.random() * 1.6,
        color: ['#E7B7C4', '#F2CBD5', '#D7A9B5', '#FFFFFF'][i % 4],
      })),
    [],
  )

  useEffect(() => {
    if (phase !== 'opening') return
    const t = window.setTimeout(() => setPhase('opened'), reduce ? 300 : 1700)
    return () => window.clearTimeout(t)
  }, [phase, reduce])

  const openGift = () => {
    if (phase !== 'closed') return
    const rect = boxRef.current?.getBoundingClientRect()
    if (rect) {
      setOrigin({
        x: (rect.left + rect.width / 2) / window.innerWidth,
        y: Math.max(0.1, (rect.top + rect.height * 0.4) / window.innerHeight),
      })
    }
    setPhase('opening')
    window.setTimeout(() => setConfettiKey((k) => k + 1), reduce ? 0 : 1100)
  }

  const wobble = () => {
    if (phase === 'closed') setWobbleKey((k) => k + 1)
  }

  const open = phase !== 'closed'

  return (
    <section
      id="gift"
      aria-labelledby="gift-title"
      className="min-h-screen-safe relative isolate flex flex-col items-center justify-center overflow-hidden px-5 py-20 text-center sm:px-8"
      style={{
        background:
          'radial-gradient(55% 40% at 50% 55%, rgba(255,255,255,0.9) 0%, rgba(255,255,255,0) 75%), linear-gradient(180deg, #F7DDE5 0%, #FFF9F4 100%)',
      }}
    >
      <FloatingParticles kinds={['sparkle', 'pearl']} count={12} />

      <Reveal>
        <SectionLabel>{c.label}</SectionLabel>
      </Reveal>
      <Reveal delay={0.1}>
        <h2 id="gift-title" lang="en" className="display mt-6 text-[clamp(2.2rem,1.3rem+4vw,4.4rem)] italic">
          {c.title}
        </h2>
      </Reveal>
      <Reveal delay={0.2}>
        <p className="mt-3 font-serif text-[clamp(1.2rem,1rem+0.9vw,1.6rem)] text-rose-text/85" lang="en">
          {c.subtitle}
        </p>
      </Reveal>

      <Reveal delay={0.25} className="relative mt-16 w-full max-w-[min(360px,78vw)] sm:mt-20">
        <motion.div
          ref={boxRef}
          className={`relative ${open || reduce ? '' : 'cursor-pointer'}`}
          whileHover={open || reduce ? undefined : { y: -8, scale: 1.03 }}
          transition={{ type: 'spring', stiffness: 260, damping: 18 }}
          onClick={wobble}
        >
          <div className={open ? '' : 'gift-idle'}>
            <motion.div
              key={wobbleKey}
              initial={{ rotate: 0 }}
              animate={wobbleKey && !reduce ? { rotate: [0, -5, 5, -3, 2, 0], y: [0, -10, 0, -4, 0, 0] } : { rotate: 0 }}
              transition={{ duration: 0.8, ease: 'easeInOut' }}
              style={{ transformOrigin: '50% 90%' }}
            >
              <GiftBoxArt phase={phase} />
            </motion.div>
          </div>

          {/* hearts & stars floating out */}
          {open && !reduce && (
            <div className="pointer-events-none absolute top-[42%] left-[50%]" aria-hidden="true">
              {floaters.map((f, i) => (
                <motion.span
                  key={i}
                  className="absolute -translate-x-1/2"
                  initial={{ x: 0, y: 0, opacity: 0, scale: 0.4 }}
                  animate={{ x: f.x, y: f.y, opacity: [0, 1, 1, 0], scale: 1, rotate: (i % 2 ? 1 : -1) * 25 }}
                  transition={{ duration: f.dur, delay: f.delay, ease: 'easeOut', repeat: Infinity, repeatDelay: 1.5 + (i % 4) }}
                >
                  {f.kind === 'heart' ? <Heart size={f.size} color={f.color} /> : <Sparkle size={f.size} color="#EBCB9F" twinkle={false} />}
                </motion.span>
              ))}
            </div>
          )}
        </motion.div>
      </Reveal>

      <div className="relative mt-8 flex min-h-[150px] w-full max-w-xl flex-col items-center" aria-live="polite">
        <AnimatePresence mode="wait">
          {phase === 'closed' && (
            <motion.div key="cta" className="flex flex-col items-center" exit={{ opacity: 0, y: -8 }} transition={{ duration: 0.4 }}>
              <LuxButton variant="solid" onClick={openGift}>
                <Gift size={16} strokeWidth={1.5} aria-hidden="true" />
                <span lang="en">{c.button}</span>
              </LuxButton>
              <p className="eyebrow mt-4 text-[0.6rem] normal-case tracking-[0.2em]" lang="en">
                {c.hint}
              </p>
            </motion.div>
          )}
          {phase === 'opened' && (
            <motion.div
              key="surprise"
              className="flex flex-col items-center"
              initial={{ opacity: 0, y: reduce ? 0 : 16, scale: reduce ? 1 : 0.97 }}
              animate={{ opacity: 1, y: 0, scale: 1 }}
              transition={{ duration: 0.9, ease: [0.22, 1, 0.36, 1] }}
            >
              <p className="display text-[clamp(2.6rem,1.6rem+4.5vw,4.8rem)] italic" lang="en">
                <span className="shimmer-text">{c.surprise}</span>
              </p>
              <p className="mt-3 max-w-md font-serif text-[clamp(1.2rem,1rem+1vw,1.65rem)] leading-snug text-rose-text" lang="en">
                {c.surpriseBody}
              </p>
            </motion.div>
          )}
        </AnimatePresence>
      </div>

      <Confetti fireKey={confettiKey} origin={origin} count={90} />
    </section>
  )
}
