import type { CSSProperties } from 'react'
import { useSvgId } from '../../hooks/useSvgId'

/** Gradient defs for pearls — render once inside an <svg>, then use `fill="url(#id)"`. */
export function PearlDefs({ id }: { id: string }) {
  return (
    <defs>
      <radialGradient id={id} cx="0.36" cy="0.32" r="0.75">
        <stop offset="0" stopColor="#FFFFFF" />
        <stop offset="0.28" stopColor="#FBF5F3" />
        <stop offset="0.7" stopColor="#EADCDD" />
        <stop offset="1" stopColor="#CDB2B9" />
      </radialGradient>
    </defs>
  )
}

/** A single pearl at (cx, cy) using a PearlDefs gradient. */
export function PearlDot({ cx, cy, r, fillId }: { cx: number; cy: number; r: number; fillId: string }) {
  return (
    <g>
      <circle cx={cx} cy={cy + r * 0.25} r={r} fill="#9B6578" opacity="0.12" />
      <circle cx={cx} cy={cy} r={r} fill={`url(#${fillId})`} />
      <circle cx={cx - r * 0.35} cy={cy - r * 0.38} r={r * 0.22} fill="#fff" opacity="0.9" />
    </g>
  )
}

interface PearlProps {
  size?: number
  className?: string
  style?: CSSProperties
}

/** Stand-alone pearl. */
export function Pearl({ size = 18, className, style }: PearlProps) {
  const id = useSvgId('pearl')
  return (
    <svg viewBox="0 0 20 20" width={size} height={size} className={className} style={style} aria-hidden="true" focusable="false">
      <PearlDefs id={id} />
      <PearlDot cx={10} cy={9.5} r={8} fillId={id} />
    </svg>
  )
}

interface PearlStrandProps {
  width?: number | string
  count?: number
  /** how deep the strand sags, in viewBox units (viewBox is 400 wide) */
  sag?: number
  className?: string
  style?: CSSProperties
}

/** A draped strand of pearls along a gentle curve. */
export function PearlStrand({ width = 320, count = 17, sag = 46, className, style }: PearlStrandProps) {
  const id = useSvgId('strand')
  const h = sag + 24
  const pearls = Array.from({ length: count }, (_, i) => {
    const t = i / (count - 1)
    const x = 12 + t * 376
    const y = 12 + 4 * sag * t * (1 - t)
    const r = 6 + Math.sin(Math.PI * t) * 2.5
    return { x, y, r }
  })
  return (
    <svg
      viewBox={`0 0 400 ${h}`}
      width={width}
      className={className}
      style={style}
      aria-hidden="true"
      focusable="false"
      preserveAspectRatio="xMidYMid meet"
    >
      <PearlDefs id={id} />
      <path d={`M12 12 Q 200 ${12 + 2 * sag} 388 12`} fill="none" stroke="#D7A9B5" strokeOpacity="0.5" strokeWidth="0.8" />
      {pearls.map((p, i) => (
        <PearlDot key={i} cx={p.x} cy={p.y} r={p.r} fillId={id} />
      ))}
    </svg>
  )
}
