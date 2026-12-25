import { useRef } from 'react'
import { motion, useReducedMotion, useScroll, useTransform } from 'motion/react'
import { content } from '../content'
import { FloatingParticles } from './FloatingParticles'
import { CakeIllustration } from './decor/Cake'
import { LuxButton, Reveal, SectionLabel } from './decor/Editorial'
import { Ribbon } from './decor/Ribbon'
import { Rose } from './decor/Rose'
import { Sparkle } from './decor/Sparkle'

/** PAGE 02 — Happy Birthday hero with the cake illustration. */
export function BirthdayHero() {
  const ref = useRef<HTMLElement>(null)
  const reduce = useReducedMotion()
  const c = content.hero
  const [titleFirst, ...titleRest] = c.title.split(' ')
  const { scrollYProgress } = useScroll({ target: ref, offset: ['start start', 'end start'] })
  const yRoseA = useTransform(scrollYProgress, [0, 1], [0, reduce ? 0 : -90])
  const yRoseB = useTransform(scrollYProgress, [0, 1], [0, reduce ? 0 : 70])
  const yCake = useTransform(scrollYProgress, [0, 1], [0, reduce ? 0 : -30])

  const goToCake = () => {
    document.getElementById('wish')?.scrollIntoView({ behavior: reduce ? 'auto' : 'smooth', block: 'start' })
  }

  return (
    <section
      id="hero"
      ref={ref}
      aria-labelledby="hero-title"
      className="min-h-screen-safe relative isolate flex items-center overflow-hidden px-5 py-20 sm:px-8"
      style={{
        background:
          'radial-gradient(70% 50% at 75% 45%, rgba(247,221,229,0.75) 0%, rgba(247,221,229,0) 70%), linear-gradient(180deg, #FFF9F4 0%, #FCEEF0 100%)',
      }}
    >
      <FloatingParticles kinds={['heart', 'sparkle']} count={12} />
      <Ribbon className="pointer-events-none absolute bottom-[4%] left-1/2 -z-10 w-[180%] max-w-none -translate-x-1/2 rotate-180 opacity-50 sm:w-[110%]" />

      <motion.div style={{ y: yRoseA }} className="pointer-events-none absolute top-6 -right-10 -z-10 sm:top-10 sm:right-4" aria-hidden="true">
        <Rose tone="white" leaves size="clamp(120px, 22vw, 210px)" rotate={-15} />
      </motion.div>
      <motion.div style={{ y: yRoseB }} className="pointer-events-none absolute bottom-10 -left-12 -z-10 sm:left-0" aria-hidden="true">
        <Rose tone="blush" size="clamp(90px, 16vw, 150px)" rotate={30} />
      </motion.div>

      <div className="mx-auto grid w-full max-w-6xl items-center gap-10 md:grid-cols-[1.05fr_1fr] md:gap-6">
        <div className="text-center md:text-left">
          <Reveal>
            <SectionLabel className="md:justify-start">{c.label}</SectionLabel>
          </Reveal>
          <Reveal delay={0.1}>
            <h2
              id="hero-title"
              lang="en"
              className="display mt-6 text-[clamp(3.4rem,1.6rem+8vw,7.5rem)] italic"
            >
              {titleFirst}
              <br />
              <span className="font-light tracking-wide not-italic">{titleRest.join(' ')}</span>
            </h2>
          </Reveal>
          <Reveal delay={0.2}>
            <p className="mt-5 font-serif text-[clamp(1.3rem,1rem+1.3vw,1.9rem)] text-rose-text italic" lang="en">
              {c.subtitle}
            </p>
          </Reveal>
          <Reveal delay={0.3}>
            <div className="mx-auto mt-7 flex max-w-md items-center gap-3 md:mx-0">
              <Sparkle size={12} color="#EBCB9F" />
              <span className="hairline flex-1" />
            </div>
            <p className="thai mt-5 text-[clamp(1.25rem,1.05rem+0.9vw,1.6rem)] font-medium text-rose-deep" lang="th">
              {c.thaiTitle}
            </p>
            <p className="thai mx-auto mt-2 max-w-md text-[clamp(1rem,0.95rem+0.3vw,1.12rem)] text-rose-text/90 md:mx-0" lang="th">
              {c.thaiBody}
            </p>
          </Reveal>
          <Reveal delay={0.45}>
            <LuxButton className="mt-9" onClick={goToCake}>
              <span lang="en">{c.button}</span>
            </LuxButton>
          </Reveal>
        </div>

        <motion.div style={{ y: yCake }} className="relative mx-auto w-full max-w-[min(440px,86vw)]">
          <div
            className="absolute inset-[8%] -z-10 rounded-full"
            style={{ background: 'radial-gradient(circle, rgba(255,255,255,0.95) 0%, rgba(255,255,255,0) 70%)' }}
            aria-hidden="true"
          />
          <Reveal y={40} delay={0.15}>
            <CakeIllustration variant="hero" className="h-auto w-full drop-shadow-[0_30px_40px_rgba(155,101,120,0.18)]" />
          </Reveal>
          <Sparkle className="absolute top-[8%] left-[6%]" size={16} color="#EBCB9F" />
          <Sparkle className="absolute top-[30%] right-[2%]" size={12} />
        </motion.div>
      </div>
    </section>
  )
}
