import { motion, useReducedMotion } from 'motion/react'
import { content } from '../content'
import { Countdown } from './Countdown'
import { FloatingParticles } from './FloatingParticles'
import { LuxButton, SectionLabel } from './decor/Editorial'
import { PearlStrand } from './decor/Pearl'
import { Ribbon } from './decor/Ribbon'
import { Rose } from './decor/Rose'
import { Sparkle } from './decor/Sparkle'
import { vars } from '../lib/css'

interface WelcomeSectionProps {
  onEnter: () => void
}

/** PAGE 01 — the full-screen gate. Nothing else renders until she enters. */
export function WelcomeSection({ onEnter }: WelcomeSectionProps) {
  const reduce = useReducedMotion()
  const c = content.welcome
  const ease = [0.22, 1, 0.36, 1] as const
  const rise = (delay: number) => ({
    initial: { opacity: 0, y: reduce ? 0 : 18 },
    animate: { opacity: 1, y: 0 },
    transition: { duration: reduce ? 0.3 : 1.1, delay: reduce ? 0 : delay, ease },
  })

  return (
    <section
      id="welcome"
      aria-labelledby="welcome-title"
      className="min-h-screen-safe relative isolate flex flex-col items-center justify-center overflow-hidden px-5 pt-16 pb-12 text-center sm:px-8"
      style={{
        background:
          'radial-gradient(80% 55% at 50% 38%, #FFFFFF 0%, rgba(255,255,255,0) 70%), linear-gradient(180deg, #FCEEF0 0%, #FFF9F4 55%, #F7DDE5 100%)',
      }}
    >
      <FloatingParticles kinds={['sparkle', 'heart', 'pearl', 'petal']} count={18} />

      {/* ribbon + roses art */}
      <Ribbon
        className="pointer-events-none absolute top-[6%] left-1/2 -z-10 w-[170%] max-w-none -translate-x-1/2 opacity-80 sm:w-[120%]"
      />
      <motion.div
        className="pointer-events-none absolute -top-10 -left-14 -z-10 sm:-top-6 sm:-left-6"
        initial={{ opacity: 0, scale: 0.9, rotate: -8 }}
        animate={{ opacity: 1, scale: 1, rotate: 0 }}
        transition={{ duration: 1.6, ease }}
      >
        <div className="bob" style={vars({ '--dur': '9s' })}>
          <Rose tone="white" leaves size="clamp(150px, 30vw, 260px)" />
        </div>
      </motion.div>
      <motion.div
        className="pointer-events-none absolute top-[14%] -left-4 -z-10 hidden sm:block"
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ duration: 1.6, delay: 0.3 }}
      >
        <Rose tone="blush" size={90} rotate={40} />
      </motion.div>
      <motion.div
        className="pointer-events-none absolute -right-16 -bottom-12 -z-10 sm:-right-8 sm:-bottom-8"
        initial={{ opacity: 0, scale: 0.9, rotate: 8 }}
        animate={{ opacity: 1, scale: 1, rotate: 0 }}
        transition={{ duration: 1.6, delay: 0.2, ease }}
      >
        <div className="bob" style={vars({ '--dur': '11s', '--delay': '-3s' })}>
          <Rose tone="blush" leaves size="clamp(170px, 34vw, 300px)" rotate={20} />
        </div>
      </motion.div>
      <motion.div
        className="pointer-events-none absolute right-[8%] bottom-[22%] -z-10 hidden md:block"
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ duration: 1.6, delay: 0.5 }}
      >
        <Rose tone="cream" size={110} rotate={-30} />
      </motion.div>

      <Sparkle className="absolute top-[18%] right-[16%]" size={18} color="#EBCB9F" style={vars({ '--delay': '-1s' })} />
      <Sparkle className="absolute top-[38%] left-[10%]" size={12} />
      <Sparkle className="absolute right-[12%] bottom-[30%]" size={14} style={vars({ '--delay': '-2s' })} />

      <div className="relative z-10 flex w-full max-w-3xl flex-col items-center">
        <motion.div {...rise(0.1)}>
          <SectionLabel>{c.label}</SectionLabel>
        </motion.div>

        <motion.p {...rise(0.25)} className="mt-6 font-serif text-lg text-rose-text/80 italic sm:text-xl" lang="en">
          {c.kicker}
        </motion.p>

        <motion.h1
          id="welcome-title"
          lang="en"
          className="display mt-4 text-[clamp(2.6rem,0.8rem+9vw,8.5rem)] font-light tracking-[0.14em] sm:tracking-[0.2em]"
          initial={{ opacity: 0, y: reduce ? 0 : 24, letterSpacing: reduce ? undefined : '0.35em' }}
          animate={{ opacity: 1, y: 0, letterSpacing: reduce ? undefined : '0.16em' }}
          transition={{ duration: reduce ? 0.3 : 1.8, delay: reduce ? 0 : 0.35, ease }}
        >
          <span className="shimmer-text">{c.name}</span>
        </motion.h1>

        <motion.div {...rise(0.6)} className="mt-5 flex items-center gap-4">
          <span className="hairline w-12 sm:w-20" />
          <p className="eyebrow text-rose-text" lang="en">
            {c.date}
          </p>
          <span className="hairline w-12 sm:w-20" />
        </motion.div>

        <motion.div {...rise(0.75)} className="mt-6 w-[min(320px,80vw)]">
          <PearlStrand width="100%" count={15} sag={26} />
        </motion.div>

        <motion.p {...rise(0.9)} className="mt-6 max-w-md font-serif text-[clamp(1.25rem,1rem+1.2vw,1.7rem)] leading-snug text-rose-text" lang="en">
          {c.tagline}
        </motion.p>

        <motion.div {...rise(1.1)} className="mt-9">
          <LuxButton variant="solid" onClick={onEnter} aria-label="Enter the surprise and start the music">
            <Sparkle size={12} color="#FFFFFF" twinkle={false} />
            <span lang="en">{c.button}</span>
            <Sparkle size={12} color="#FFFFFF" twinkle={false} />
          </LuxButton>
        </motion.div>

        <motion.div {...rise(1.3)} className="mt-10 w-full">
          <Countdown />
        </motion.div>
      </div>
    </section>
  )
}
