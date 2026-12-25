import type { CSSProperties } from 'react'
import { useSvgId } from '../../hooks/useSvgId'

export type RoseTone = 'white' | 'blush' | 'cream'

const TONES: Record<RoseTone, { shadow: string; mid: string; light: string; edge: string; heart: string }> = {
  white: { shadow: '#E6CDD0', mid: '#F8EFEE', light: '#FFFFFF', edge: '#D8B7BF', heart: '#DDBBC3' },
  cream: { shadow: '#EBD5C8', mid: '#FBF1E8', light: '#FFFDF9', edge: '#D9BBAE', heart: '#E2C3B6' },
  blush: { shadow: '#D795AA', mid: '#F1C3D0', light: '#FCE9EE', edge: '#C2849A', heart: '#B97389' },
}

const PETAL = 'M0 0 C -26 -6 -40 -40 -14 -56 C -6 -61 6 -61 14 -56 C 40 -40 26 -6 0 0 Z'
const PETAL_EDGE = 'M -16 -53 C -7 -58.5 7 -58.5 16 -53'
const LEAF = 'M0 0 C 18 -12 48 -12 72 4 C 50 18 20 18 0 0 Z'

interface RoseArtProps {
  tone?: RoseTone
  leaves?: boolean
  /** extra rotation of the whole bloom, degrees */
  rotate?: number
}

/**
 * A layered, top-down rose drawn around (0,0) with a ~62px radius.
 * Embed inside any <svg>; gradients are instance-unique.
 */
export function RoseArt({ tone = 'white', leaves = false, rotate = 0 }: RoseArtProps) {
  const id = useSvgId('rose')
  const c = TONES[tone]
  return (
    <g transform={`rotate(${rotate})`}>
      <defs>
        <radialGradient id={`${id}-p`} cx="0" cy="0" r="62" gradientUnits="userSpaceOnUse">
          <stop offset="0" stopColor={c.shadow} />
          <stop offset="0.45" stopColor={c.mid} />
          <stop offset="0.9" stopColor={c.light} />
          <stop offset="1" stopColor={c.light} />
        </radialGradient>
        <radialGradient id={`${id}-in`} cx="0" cy="0" r="34" gradientUnits="userSpaceOnUse">
          <stop offset="0" stopColor={c.heart} />
          <stop offset="0.6" stopColor={c.shadow} />
          <stop offset="1" stopColor={c.light} />
        </radialGradient>
        <radialGradient id={`${id}-sh`} cx="0.5" cy="0.5" r="0.5">
          <stop offset="0" stopColor="#9B6578" stopOpacity="0.22" />
          <stop offset="1" stopColor="#9B6578" stopOpacity="0" />
        </radialGradient>
        <linearGradient id={`${id}-leaf`} x1="0" y1="0" x2="1" y2="0">
          <stop offset="0" stopColor="#A9B89F" />
          <stop offset="1" stopColor="#D5DECB" />
        </linearGradient>
      </defs>

      {/* soft contact shadow */}
      <ellipse cx="4" cy="8" rx="70" ry="66" fill={`url(#${id}-sh)`} />

      {leaves && (
        <g>
          {[-30, 150, 60].map((r) => (
            <g key={r} transform={`rotate(${r}) translate(30 0)`}>
              <path d={LEAF} fill={`url(#${id}-leaf)`} />
              <path d="M2 1 C 22 -3 48 -2 70 4" fill="none" stroke="#fff" strokeOpacity="0.55" strokeWidth="1" />
            </g>
          ))}
        </g>
      )}

      {/* outer ring */}
      {[0, 72, 144, 216, 288].map((r) => (
        <g key={`o${r}`} transform={`rotate(${r + 8})`}>
          <path d={PETAL} fill={`url(#${id}-p)`} stroke={c.edge} strokeOpacity="0.45" strokeWidth="0.8" />
          <path d={PETAL_EDGE} fill="none" stroke="#fff" strokeOpacity="0.85" strokeWidth="1.4" strokeLinecap="round" />
        </g>
      ))}
      {/* middle ring */}
      {[36, 108, 180, 252, 324].map((r) => (
        <g key={`m${r}`} transform={`rotate(${r}) scale(0.76)`}>
          <path d={PETAL} fill={`url(#${id}-p)`} stroke={c.edge} strokeOpacity="0.5" strokeWidth="1" />
          <path d={PETAL_EDGE} fill="none" stroke="#fff" strokeOpacity="0.8" strokeWidth="1.6" strokeLinecap="round" />
        </g>
      ))}
      {/* inner ring */}
      {[15, 105, 195, 285].map((r) => (
        <g key={`i${r}`} transform={`rotate(${r}) scale(0.52)`}>
          <path d={PETAL} fill={`url(#${id}-in)`} stroke={c.edge} strokeOpacity="0.55" strokeWidth="1.4" />
          <path d={PETAL_EDGE} fill="none" stroke="#fff" strokeOpacity="0.75" strokeWidth="2" strokeLinecap="round" />
        </g>
      ))}
      {/* cupped centre swirl */}
      <g>
        <circle r="15" fill={`url(#${id}-in)`} />
        <path d="M -13 3 C -16 -10 -3 -18 9 -12 C 0 -13 -9 -7 -7 4 Z" fill={c.mid} stroke={c.edge} strokeOpacity="0.6" strokeWidth="0.8" />
        <path d="M 12 -4 C 16 9 4 17 -8 12 C 1 12 9 7 7 -4 Z" fill={c.light} stroke={c.edge} strokeOpacity="0.6" strokeWidth="0.8" />
        <path d="M -5 -6 C 2 -9 8 -3 5 3 C 3 -1 -1 -3 -5 -6 Z" fill={c.shadow} />
        <path d="M -2 2 C -4 -3 1 -6 4 -3" fill="none" stroke={c.heart} strokeWidth="1.2" strokeLinecap="round" />
      </g>
    </g>
  )
}

interface RoseProps extends RoseArtProps {
  size?: number | string
  className?: string
  style?: CSSProperties
}

/** Stand-alone rose illustration. */
export function Rose({ size = 120, className, style, ...art }: RoseProps) {
  const pad = art.leaves ? 110 : 76
  return (
    <svg
      viewBox={`${-pad} ${-pad} ${pad * 2} ${pad * 2}`}
      className={className}
      style={{ width: size, height: size, ...style }}
      aria-hidden="true"
      focusable="false"
    >
      <RoseArt {...art} />
    </svg>
  )
}
