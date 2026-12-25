import type { CSSProperties } from 'react'
import { useSvgId } from '../../hooks/useSvgId'

interface RibbonProps {
  className?: string
  style?: CSSProperties
  /** 'swoosh' = long flowing satin ribbon, 'tail' = short curled piece */
  variant?: 'swoosh' | 'tail'
}

/** A flowing satin ribbon with folds and a soft sheen. */
export function Ribbon({ className, style, variant = 'swoosh' }: RibbonProps) {
  const id = useSvgId('ribbon')
  const d =
    variant === 'swoosh'
      ? 'M -20 150 C 90 40, 190 40, 260 110 S 420 200, 520 90 S 640 20, 720 70'
      : 'M 10 30 C 60 0, 110 10, 120 50 S 170 110, 230 80'
  const vb = variant === 'swoosh' ? '0 0 700 220' : '0 0 240 120'
  const w = variant === 'swoosh' ? 26 : 16
  return (
    <svg viewBox={vb} className={className} style={style} aria-hidden="true" focusable="false" preserveAspectRatio="xMidYMid meet">
      <defs>
        <linearGradient id={`${id}-satin`} x1="0" y1="0" x2="700" y2="0" gradientUnits="userSpaceOnUse">
          <stop offset="0" stopColor="#E9BCC8" />
          <stop offset="0.12" stopColor="#F8DCE3" />
          <stop offset="0.24" stopColor="#D49AAC" />
          <stop offset="0.38" stopColor="#F6D4DD" />
          <stop offset="0.5" stopColor="#FBE7EC" />
          <stop offset="0.62" stopColor="#D8A2B3" />
          <stop offset="0.76" stopColor="#F5D2DB" />
          <stop offset="0.88" stopColor="#DCA9B8" />
          <stop offset="1" stopColor="#F3CCD6" />
        </linearGradient>
      </defs>
      {/* shadow */}
      <path d={d} fill="none" stroke="#9B6578" strokeOpacity="0.1" strokeWidth={w} strokeLinecap="round" transform="translate(0 9)" />
      {/* satin body */}
      <path d={d} fill="none" stroke={`url(#${id}-satin)`} strokeWidth={w} strokeLinecap="round" />
      {/* fine stitched edge */}
      <path d={d} fill="none" stroke="#fff" strokeOpacity="0.35" strokeWidth="0.8" strokeDasharray="2 5" transform={`translate(0 ${w * 0.32})`} />
      {/* sheen */}
      <path d={d} fill="none" stroke="#fff" strokeOpacity="0.55" strokeWidth={w * 0.18} strokeLinecap="round" transform={`translate(0 ${-w * 0.22})`} />
    </svg>
  )
}

/** A satin bow drawn around (0,0), ~130 wide. Embed inside an <svg>. */
export function BowArt({ scale = 1 }: { scale?: number }) {
  const id = useSvgId('bow')
  return (
    <g transform={`scale(${scale})`}>
      <defs>
        <linearGradient id={`${id}-l`} x1="0" y1="0" x2="1" y2="1">
          <stop offset="0" stopColor="#F9DEE5" />
          <stop offset="0.45" stopColor="#E7B2C1" />
          <stop offset="0.75" stopColor="#F4CDD7" />
          <stop offset="1" stopColor="#C98A9D" />
        </linearGradient>
        <linearGradient id={`${id}-r`} x1="1" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#F9DEE5" />
          <stop offset="0.45" stopColor="#E3AABA" />
          <stop offset="0.75" stopColor="#F2C8D3" />
          <stop offset="1" stopColor="#C4859A" />
        </linearGradient>
        <linearGradient id={`${id}-t`} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#E2A9B9" />
          <stop offset="1" stopColor="#F3CCD6" />
        </linearGradient>
      </defs>
      {/* tails */}
      <path d="M -6 6 C -16 30 -28 50 -40 70 L -27 66 L -22 80 C -10 56 0 32 4 8 Z" fill={`url(#${id}-t)`} />
      <path d="M 6 6 C 18 28 32 46 46 62 L 32 62 L 30 76 C 14 54 2 32 -4 8 Z" fill={`url(#${id}-t)`} />
      {/* loops */}
      <path d="M -2 0 C -22 -36 -66 -46 -64 -14 C -62 12 -24 12 -2 0 Z" fill={`url(#${id}-l)`} />
      <path d="M 2 0 C 22 -36 66 -46 64 -14 C 62 12 24 12 2 0 Z" fill={`url(#${id}-r)`} />
      {/* inner folds */}
      <path d="M -6 -2 C -22 -22 -48 -28 -50 -14 C -40 -18 -22 -12 -6 -2 Z" fill="#C88A9D" opacity="0.45" />
      <path d="M 6 -2 C 22 -22 48 -28 50 -14 C 40 -18 22 -12 6 -2 Z" fill="#C88A9D" opacity="0.45" />
      {/* sheen */}
      <path d="M -54 -24 C -44 -34 -28 -30 -18 -20" fill="none" stroke="#fff" strokeOpacity="0.75" strokeWidth="2.2" strokeLinecap="round" />
      <path d="M 54 -24 C 44 -34 28 -30 18 -20" fill="none" stroke="#fff" strokeOpacity="0.6" strokeWidth="2" strokeLinecap="round" />
      {/* knot */}
      <rect x="-11" y="-12" width="22" height="22" rx="8" fill={`url(#${id}-l)`} stroke="#C48D9E" strokeOpacity="0.4" />
      <path d="M -6 -6 C -2 -9 3 -9 6 -6" fill="none" stroke="#fff" strokeOpacity="0.8" strokeWidth="1.6" strokeLinecap="round" />
    </g>
  )
}
