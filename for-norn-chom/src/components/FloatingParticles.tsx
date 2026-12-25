import { useState, type CSSProperties } from 'react'
import { useReducedMotion } from 'motion/react'
import { Heart, Sparkle } from './decor/Sparkle'

type Kind = 'heart' | 'sparkle' | 'petal' | 'pearl'

interface FloatingParticlesProps {
  /** which particle kinds to mix */
  kinds?: Kind[]
  /** count on wider screens (mobile automatically uses ~half) */
  count?: number
  /** petals fall from the top; everything else rises */
  className?: string
}

interface Particle {
  key: string
  kind: Kind
  left: number
  size: number
  style: CSSProperties
}

const COLORS = ['#E7B7C4', '#F2CBD5', '#D7A9B5', '#F7DDE5', '#EBC3CE']

function Petal({ size, color }: { size: number; color: string }) {
  return (
    <svg viewBox="0 0 20 24" width={size} height={size * 1.2} aria-hidden="true" focusable="false">
      <path d="M10 0 C 18 6 20 16 10 24 C 0 16 2 6 10 0 Z" fill={color} />
      <path d="M10 3 C 12 9 12 15 10 21" fill="none" stroke="#fff" strokeOpacity="0.5" strokeWidth="0.8" />
    </svg>
  )
}

function makeParticles(kinds: Kind[], count: number): Particle[] {
  const isSmall = typeof window !== 'undefined' && window.matchMedia('(max-width: 640px)').matches
  const n = isSmall ? Math.max(4, Math.round(count * 0.5)) : count
  return Array.from({ length: n }, (_, i) => {
    const kind = kinds[i % kinds.length]
    const size = kind === 'sparkle' ? 8 + Math.random() * 10 : kind === 'pearl' ? 5 + Math.random() * 5 : 10 + Math.random() * 12
    const dur = (kind === 'petal' ? 14 : 12) + Math.random() * 12
    return {
      key: `${kind}-${i}`,
      kind,
      left: Math.random() * 96 + 2,
      size,
      style: {
        '--dur': `${dur.toFixed(1)}s`,
        '--delay': `${(-Math.random() * dur).toFixed(1)}s`,
        '--drift': `${Math.round((Math.random() - 0.5) * 90)}px`,
        '--spin': `${Math.round((Math.random() - 0.5) * 160)}deg`,
        '--scale': (0.75 + Math.random() * 0.5).toFixed(2),
        '--alpha': (0.45 + Math.random() * 0.45).toFixed(2),
      } as CSSProperties,
    }
  })
}

/** Lightweight CSS-animated hearts / sparkles / petals. Disabled for reduced motion. */
export function FloatingParticles({ kinds = ['heart', 'sparkle', 'petal'], count = 16, className = '' }: FloatingParticlesProps) {
  const reduce = useReducedMotion()
  const [particles] = useState(() => makeParticles(kinds, count))
  if (reduce) return null

  return (
    <div className={`particle-track ${className}`} aria-hidden="true">
      {particles.map((p, i) => {
        const color = COLORS[i % COLORS.length]
        const isPetal = p.kind === 'petal'
        return (
          <span key={p.key} className={isPetal ? 'petal' : 'particle'} style={{ ...p.style, left: `${p.left}%` }}>
            {p.kind === 'heart' && <Heart size={p.size} color={color} />}
            {p.kind === 'sparkle' && <Sparkle size={p.size} color={i % 2 ? '#D7A9B5' : '#EBCB9F'} twinkle={false} />}
            {p.kind === 'petal' && <Petal size={p.size} color={color} />}
            {p.kind === 'pearl' && (
              <span
                className="block rounded-full"
                style={{
                  width: p.size,
                  height: p.size,
                  background: 'radial-gradient(circle at 35% 30%, #fff 0%, #f8eeee 40%, #d9c3cb 100%)',
                }}
              />
            )}
          </span>
        )
      })}
    </div>
  )
}
