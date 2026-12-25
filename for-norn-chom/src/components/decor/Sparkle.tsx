import type { CSSProperties } from 'react'

export const SPARKLE_PATH = 'M0 -10 C 1 -2.5 2.5 -1 10 0 C 2.5 1 1 2.5 0 10 C -1 2.5 -2.5 1 -10 0 C -2.5 -1 -1 -2.5 0 -10 Z'
export const HEART_PATH =
  'M12 21.35l-1.45-1.32C5.4 15.36 2 12.28 2 8.5 2 5.42 4.42 3 7.5 3c1.74 0 3.41.81 4.5 2.09C13.09 3.81 14.76 3 16.5 3 19.58 3 22 5.42 22 8.5c0 3.78-3.4 6.86-8.55 11.54L12 21.35z'

interface SparkleProps {
  size?: number
  color?: string
  className?: string
  style?: CSSProperties
  twinkle?: boolean
}

/** A delicate four-point sparkle. */
export function Sparkle({ size = 16, color = '#D7A9B5', className, style, twinkle = true }: SparkleProps) {
  return (
    <svg viewBox="-11 -11 22 22" width={size} height={size} className={className} style={style} aria-hidden="true" focusable="false">
      <path d={SPARKLE_PATH} fill={color} className={twinkle ? 'twinkle' : undefined} />
    </svg>
  )
}

interface HeartProps {
  size?: number
  color?: string
  className?: string
  style?: CSSProperties
}

export function Heart({ size = 16, color = '#E7B7C4', className, style }: HeartProps) {
  return (
    <svg viewBox="0 0 24 24" width={size} height={size} className={className} style={style} aria-hidden="true" focusable="false">
      <path d={HEART_PATH} fill={color} />
      <path d="M6.2 6.6c1-1.1 2.6-1.2 3.6-.3" fill="none" stroke="#fff" strokeOpacity="0.7" strokeWidth="1.2" strokeLinecap="round" />
    </svg>
  )
}
