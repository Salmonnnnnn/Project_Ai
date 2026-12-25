import { useEffect, useRef, useState } from 'react'
import { AnimatePresence, motion, useReducedMotion } from 'motion/react'
import { RotateCcw, Wind } from 'lucide-react'
import { content } from '../content'
import { Confetti } from './Confetti'
import { FloatingParticles } from './FloatingParticles'
import { CakeIllustration } from './decor/Cake'
import { LuxButton, Reveal, SectionLabel } from './decor/Editorial'
import { Sparkle } from './decor/Sparkle'

type Phase = 'idle' | 'wishing' | 'blown'

const BURST = Array.from({ length: 12 }, (_, i) => {
  const angle = (i / 12) * Math.PI * 2
  const dist = 120 + (i % 3) * 40
  return { x: Math.cos(angle) * dist, y: Math.sin(angle) * dist * 0.8 - 40, size: 10 + (i % 4) * 4, delay: (i % 4) * 0.06 }
})

/** PAGE 03 — interactive cake: make a wish, then blow out the candles. */
export function BirthdayCake() {
  const c = content.wish
  const reduce = useReducedMotion()
  const [phase, setPhase] = useState<Phase>('idle')
  const [canBlow, setCanBlow] = useState(false)
  const [blowKey, setBlowKey] = useState(0)
  const [confettiKey, setConfettiKey] = useState(0)
  const [origin, setOrigin] = useState({ x: 0.5, y: 0.4 })
  const cakeRef = useRef<HTMLDivElement>(null)

  // reveal the "Blow the Candles" button after a quiet moment of wishing
  useEffect(() => {
    if (phase !== 'wishing') return
    setCanBlow(false)
    const t = window.setTimeout(() => setCanBlow(true), reduce ? 400 : 2200)
    return () => window.clearTimeout(t)
  }, [phase, reduce])

  const makeWish = () => setPhase('wishing')

  const blow = () => {
    const rect = cakeRef.current?.getBoundingClientRect()
    if (rect) {
      setOrigin({
        x: (rect.left + rect.width / 2) / window.innerWidth,
        y: Math.max(0.1, (rect.top + rect.height * 0.3) / window.innerHeight),
      })
    }
    setPhase('blown')
    setBlowKey((k) => k + 1)
    setConfettiKey((k) => k + 1)
  }

  const lightAgain = () => {
    setPhase('idle')
    setCanBlow(false)
  }

  const swap = {
    initial: { opacity: 0, y: reduce ? 0 : 12 },
    animate: { opacity: 1, y: 0 },
    exit: { opacity: 0, y: reduce ? 0 : -8 },
    transition: { duration: 0.5, ease: [0.22, 1, 0.36, 1] as const },
  }

  return (
    <section
      id="wish"
      aria-labelledby="wish-title"
      className="min-h-screen-safe relative isolate flex flex-col items-center justify-center overflow-hidden px-5 py-20 text-center sm:px-8"
      style={{
        background:
          'radial-gradient(60% 45% at 50% 55%, rgba(255,240,220,0.7) 0%, rgba(255,240,220,0) 70%), linear-gradient(180deg, #FCEEF0 0%, #F7DDE5 100%)',
      }}
    >
      <FloatingParticles kinds={['petal']} count={14} />

      {/* soft vignette while wishing */}
      <AnimatePresence>
        {phase === 'wishing' && (
          <motion.div
            key="vignette"
            className="pointer-events-none absolute inset-0 -z-10"
            style={{ background: 'radial-gradient(60% 55% at 50% 50%, rgba(255,255,255,0) 30%, rgba(155,101,120,0.22) 100%)' }}
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            transition={{ duration: 1.2 }}
            aria-hidden="true"
          />
        )}
      </AnimatePresence>

      <Reveal>
        <SectionLabel>{c.label}</SectionLabel>
      </Reveal>
      <Reveal delay={0.1}>
        <h2 id="wish-title" lang="en" className="display mt-6 text-[clamp(2.2rem,1.3rem+4vw,4.4rem)] italic">
          {c.title}
        </h2>
      </Reveal>
      <Reveal delay={0.2}>
        <p className="mt-4 font-serif text-[clamp(1.15rem,1rem+0.8vw,1.5rem)] text-rose-text/85" lang="en">
          {c.subtitle}
        </p>
      </Reveal>

      <Reveal delay={0.25} className="relative mt-6 w-full max-w-[min(420px,84vw)]">
        <div ref={cakeRef} className="relative">
          <CakeIllustration
            variant="wish"
            lit={phase !== 'blown'}
            blowKey={blowKey}
            className="h-auto w-full"
            title="A birthday cake with three candles"
          />
          {/* sparkle burst */}
          {phase === 'blown' && !reduce && (
            <div key={`burst-${blowKey}`} className="pointer-events-none absolute top-[22%] left-1/2" aria-hidden="true">
              {BURST.map((b, i) => (
                <motion.span
                  key={i}
                  className="absolute"
                  initial={{ x: 0, y: 0, scale: 0, opacity: 0 }}
                  animate={{ x: b.x, y: b.y, scale: [0, 1.2, 0.8], opacity: [0, 1, 0] }}
                  transition={{ duration: 1.6, delay: b.delay, ease: 'easeOut' }}
                >
                  <Sparkle size={b.size} color={i % 2 ? '#EBCB9F' : '#FFFFFF'} twinkle={false} />
                </motion.span>
              ))}
            </div>
          )}
        </div>
      </Reveal>

      <div className="relative mt-4 flex min-h-[150px] w-full max-w-lg flex-col items-center justify-start" aria-live="polite">
        <AnimatePresence mode="wait">
          {phase === 'idle' && (
            <motion.div key="idle" {...swap}>
              <LuxButton variant="solid" onClick={makeWish}>
                <Sparkle size={12} color="#FFFFFF" twinkle={false} />
                <span lang="en">{c.makeWish}</span>
              </LuxButton>
            </motion.div>
          )}

          {phase === 'wishing' && (
            <motion.div key="wishing" {...swap} className="flex flex-col items-center">
              <p className="font-serif text-[clamp(1.4rem,1.1rem+1.3vw,2rem)] text-rose-text italic" lang="en">
                {c.closeEyes}
              </p>
              <p className="thai mt-1 text-base text-rose-text/85" lang="th">
                {c.closeEyesThai}
              </p>
              <div className="mt-6 min-h-[52px]">
                <AnimatePresence>
                  {canBlow && (
                    <motion.div key="blow" initial={{ opacity: 0, scale: 0.95 }} animate={{ opacity: 1, scale: 1 }} transition={{ duration: 0.6 }}>
                      <LuxButton onClick={blow}>
                        <Wind size={16} strokeWidth={1.5} aria-hidden="true" />
                        <span lang="en">{c.blow}</span>
                      </LuxButton>
                    </motion.div>
                  )}
                </AnimatePresence>
              </div>
            </motion.div>
          )}

          {phase === 'blown' && (
            <motion.div key="blown" {...swap} className="flex flex-col items-center">
              <p className="font-serif text-[clamp(1.6rem,1.2rem+1.8vw,2.4rem)] text-rose-text italic" lang="en">
                {c.done}
              </p>
              <p className="thai mt-1 text-base text-rose-text/85" lang="th">
                {c.doneThai}
              </p>
              <LuxButton variant="ghost" className="mt-6" onClick={lightAgain}>
                <RotateCcw size={14} strokeWidth={1.5} aria-hidden="true" />
                <span lang="en">{c.reset}</span>
              </LuxButton>
            </motion.div>
          )}
        </AnimatePresence>
      </div>

      <Confetti fireKey={confettiKey} origin={origin} count={110} />
    </section>
  )
}
