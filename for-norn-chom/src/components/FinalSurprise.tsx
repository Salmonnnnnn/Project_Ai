import { useEffect, useRef, useState } from 'react'
import { RotateCcw } from 'lucide-react'
import { content } from '../content'
import { vars } from '../lib/css'
import { Confetti } from './Confetti'
import { FloatingParticles } from './FloatingParticles'
import { LuxButton, Reveal, SectionLabel } from './decor/Editorial'
import { Pearl, PearlStrand } from './decor/Pearl'
import { Ribbon } from './decor/Ribbon'
import { Rose } from './decor/Rose'
import { Heart, Sparkle } from './decor/Sparkle'

interface FinalSurpriseProps {
  onReplay: () => void
}

/** PAGE 06 — breathtaking editorial finale with celebratory rain & replay gate. */
export function FinalSurprise({ onReplay }: FinalSurpriseProps) {
  const c = content.finale
  const sectionRef = useRef<HTMLElement>(null)
  const [confettiKey, setConfettiKey] = useState(0)

  useEffect(() => {
    const el = sectionRef.current
    if (!el || typeof IntersectionObserver === 'undefined') return
    let fired = false
    const observer = new IntersectionObserver(
      (entries) => {
        if (!fired && entries.some((entry) => entry.isIntersecting)) {
          fired = true
          setConfettiKey(1)
          observer.disconnect()
        }
      },
      { threshold: 0.35 },
    )
    observer.observe(el)
    return () => observer.disconnect()
  }, [])

  return (
    <section
      id="finale"
      ref={sectionRef}
      aria-labelledby="finale-title"
      className="min-h-screen-safe relative isolate flex flex-col items-center justify-center overflow-hidden px-5 pt-24 pb-32 text-center sm:px-8 sm:pb-28"
      style={{
        background:
          'radial-gradient(75% 55% at 50% 45%, #FFFFFF 0%, rgba(255,249,244,0.72) 48%, rgba(255,255,255,0) 76%), linear-gradient(180deg, #F7DDE5 0%, #FCEEF0 48%, #FFF9F4 100%)',
      }}
    >
      <FloatingParticles kinds={['heart', 'sparkle', 'petal', 'pearl']} count={18} />

      {/* Satin ribbons */}
      <Ribbon className="pointer-events-none absolute top-[5%] left-1/2 -z-10 w-[175%] max-w-none -translate-x-1/2 opacity-75 sm:w-[115%]" />
      <Ribbon
        className="pointer-events-none absolute bottom-[6%] left-1/2 -z-10 w-[175%] max-w-none -translate-x-1/2 rotate-180 opacity-55 sm:w-[115%]"
      />

      {/* Corner white, blush, and cream roses */}
      <div className="pointer-events-none absolute -top-12 -left-14 -z-10 sm:-top-8 sm:-left-6" aria-hidden="true">
        <div className="bob" style={vars({ '--dur': '10s' })}>
          <Rose tone="white" leaves size="clamp(150px, 28vw, 250px)" rotate={-10} />
        </div>
      </div>
      <div className="pointer-events-none absolute top-10 -right-14 -z-10 sm:top-12 sm:-right-6" aria-hidden="true">
        <div className="bob" style={vars({ '--dur': '11.5s', '--delay': '-2.5s' })}>
          <Rose tone="cream" size="clamp(115px, 20vw, 185px)" rotate={24} />
        </div>
      </div>
      <div className="pointer-events-none absolute -bottom-14 -right-14 -z-10 sm:-right-6 sm:-bottom-10" aria-hidden="true">
        <div className="bob" style={vars({ '--dur': '9.5s', '--delay': '-4s' })}>
          <Rose tone="blush" leaves size="clamp(165px, 32vw, 280px)" rotate={18} />
        </div>
      </div>
      <div className="pointer-events-none absolute bottom-16 -left-10 -z-10 hidden sm:block" aria-hidden="true">
        <div className="bob" style={vars({ '--dur': '12s', '--delay': '-1.5s' })}>
          <Rose tone="white" size={125} rotate={-32} />
        </div>
      </div>

      {/* Delicate ambient sparkles */}
      <Sparkle className="pointer-events-none absolute top-[18%] left-[12%]" size={16} color="#EBCB9F" style={vars({ '--delay': '-0.8s' })} />
      <Sparkle className="pointer-events-none absolute top-[24%] right-[14%]" size={14} style={vars({ '--delay': '-2.1s' })} />
      <Sparkle className="pointer-events-none absolute bottom-[26%] left-[16%]" size={12} style={vars({ '--delay': '-1.4s' })} />
      <Sparkle className="pointer-events-none absolute right-[15%] bottom-[28%]" size={18} color="#EBCB9F" style={vars({ '--delay': '-3s' })} />

      <div className="relative z-10 flex w-full max-w-3xl flex-col items-center">
        <Reveal>
          <SectionLabel>{c.label}</SectionLabel>
        </Reveal>

        <Reveal delay={0.12}>
          <p className="mt-6 font-serif text-[clamp(1.35rem,1.05rem+1.2vw,1.95rem)] text-rose-text/85 italic" lang="en">
            {c.title}
          </p>
        </Reveal>

        {/* Keepsake editorial card */}
        <Reveal delay={0.24} className="mt-7 w-full max-w-2xl">
          <div className="glass relative rounded-[2rem] px-6 py-9 sm:px-12 sm:py-12">
            <Sparkle className="pointer-events-none absolute top-5 left-6" size={13} color="#EBCB9F" />
            <Sparkle className="pointer-events-none absolute right-6 bottom-5" size={13} color="#D7A9B5" />

            <p
              className="font-serif text-[clamp(1.65rem,1.2rem+2vw,2.75rem)] leading-[1.24] font-normal text-rose-text"
              lang="en"
            >
              &ldquo;{c.body}&rdquo;
            </p>

            <div className="mx-auto mt-6 flex max-w-xs items-center justify-center gap-3" aria-hidden="true">
              <span className="hairline flex-1" />
              <Heart size={15} color="#E3AABA" />
              <span className="hairline flex-1" />
            </div>

            <p
              className="thai mt-5 text-[clamp(1.12rem,1rem+0.6vw,1.42rem)] font-normal text-rose-deep"
              lang="th"
            >
              {c.thai}
            </p>
          </div>
        </Reveal>

        {/* Grand finale signature */}
        <Reveal delay={0.38}>
          <h2
            id="finale-title"
            lang="en"
            className="display mt-10 text-[clamp(2.5rem,1.35rem+5.4vw,5.4rem)] italic"
          >
            <span className="shimmer-text">{c.name}</span>
          </h2>
        </Reveal>

        <Reveal delay={0.48}>
          <div className="mt-5 flex items-center justify-center gap-3">
            <span className="hairline w-10 sm:w-16" />
            <Pearl size={11} />
            <p className="eyebrow tracking-[0.38em] text-rose-text" lang="en">
              {c.date}
            </p>
            <Pearl size={11} />
            <span className="hairline w-10 sm:w-16" />
          </div>
        </Reveal>

        <Reveal delay={0.56} className="mt-5 w-[min(280px,74vw)]">
          <PearlStrand width="100%" count={15} sag={22} />
        </Reveal>

        <Reveal delay={0.66} className="mt-8">
          <LuxButton variant="solid" onClick={onReplay}>
            <RotateCcw size={15} strokeWidth={1.6} aria-hidden="true" />
            <span lang="en">{c.button}</span>
            <Sparkle size={11} color="#FFFFFF" twinkle={false} />
          </LuxButton>
        </Reveal>
      </div>

      <Confetti fireKey={confettiKey} mode="rain" count={95} />
    </section>
  )
}
