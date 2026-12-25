import { AnimatePresence, motion, useReducedMotion } from 'motion/react'
import { useSvgId } from '../../hooks/useSvgId'
import { RoseArt } from './Rose'
import { PearlDefs, PearlDot } from './Pearl'
import { BowArt } from './Ribbon'

/** Builds a frosting rim with organic drips along the front of an ellipse. */
function dripPath(cx: number, cy: number, rx: number, ry: number, lengths: number[]): string {
  const thick = 7
  const yAt = (x: number) => cy + ry * Math.sqrt(Math.max(0, 1 - ((x - cx) / rx) ** 2)) + thick
  const n = lengths.length
  const seg = (2 * rx) / n
  let d = `M ${cx - rx} ${cy} A ${rx} ${ry} 0 0 0 ${cx + rx} ${cy} L ${cx + rx} ${yAt(cx + rx)}`
  for (let k = 0; k < n; k++) {
    const xa = cx + rx - k * seg
    const xb = xa - seg
    const xm = (xa + xb) / 2
    const h = seg * 0.26
    const L = lengths[k]
    const y1 = yAt(xm + h)
    const y2 = yAt(xm - h)
    d += ` L ${xm + h} ${y1}`
    d += ` C ${xm + h} ${y1 + L * 1.3} ${xm - h} ${y2 + L * 1.3} ${xm - h} ${y2}`
    d += ` L ${xb} ${yAt(xb)}`
  }
  d += ` L ${cx - rx} ${cy} Z`
  return d
}

function frontPearls(cx: number, cy: number, rx: number, ry: number, count: number) {
  return Array.from({ length: count }, (_, i) => {
    const t = (i + 0.5) / count
    const angle = Math.PI - t * Math.PI // left → right along the front
    return { x: cx + rx * Math.cos(angle), y: cy + ry * Math.sin(angle) }
  })
}

const BOTTOM_DRIPS = [10, 22, 8, 16, 26, 9, 18, 12, 24, 8, 15, 20]
const TOP_DRIPS = [8, 16, 6, 14, 18, 7, 12, 15]

/** A tiny five-petal blossom around (0,0). */
function Blossom({ x, y, s = 1, fill = '#FFFFFF' }: { x: number; y: number; s?: number; fill?: string }) {
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`}>
      {[0, 72, 144, 216, 288].map((r) => (
        <ellipse key={r} cx="0" cy="-6" rx="4.6" ry="6.4" transform={`rotate(${r})`} fill={fill} stroke="#E3C6CD" strokeWidth="0.6" />
      ))}
      <circle r="2.6" fill="#EBCB9F" />
      <circle r="1" cx="-0.7" cy="-0.7" fill="#fff" />
    </g>
  )
}

function Leaf({ x, y, r, s = 1 }: { x: number; y: number; r: number; s?: number }) {
  return (
    <g transform={`translate(${x} ${y}) rotate(${r}) scale(${s})`}>
      <path d="M0 0 C 8 -6 22 -6 32 2 C 22 9 9 8 0 0 Z" fill="#BFCBB4" />
      <path d="M1 0.5 C 10 -1 22 -0.5 31 2" fill="none" stroke="#fff" strokeOpacity="0.55" strokeWidth="0.7" />
    </g>
  )
}

const CANDLES = [
  { x: 168, base: 177, h: 50, flameClass: 'flame' },
  { x: 200, base: 182, h: 62, flameClass: 'flame flame--b' },
  { x: 232, base: 177, h: 50, flameClass: 'flame flame--c' },
]

interface CakeProps {
  variant: 'hero' | 'wish'
  lit?: boolean
  /** increments each time candles are blown out (restarts smoke) */
  blowKey?: number
  className?: string
  title?: string
}

export function CakeIllustration({ variant, lit = true, blowKey = 0, className, title }: CakeProps) {
  const id = useSvgId('cake')
  const reduce = useReducedMotion()
  const pearlId = `${id}-pearl`
  const bottomPearls = frontPearls(200, 382, 130, 22, 15)
  const topPearls = frontPearls(200, 259, 75, 13, 10)

  return (
    <svg
      viewBox="0 0 400 460"
      className={className}
      role="img"
      aria-label={title ?? 'A pink and cream birthday cake with white roses and a satin ribbon'}
    >
      <defs>
        <linearGradient id={`${id}-pink`} x1="0" y1="0" x2="1" y2="0">
          <stop offset="0" stopColor="#E3AABA" />
          <stop offset="0.18" stopColor="#F3CCD6" />
          <stop offset="0.45" stopColor="#FCE6EC" />
          <stop offset="0.72" stopColor="#F4CDD7" />
          <stop offset="1" stopColor="#DA9EB0" />
        </linearGradient>
        <linearGradient id={`${id}-cream`} x1="0" y1="0" x2="1" y2="0">
          <stop offset="0" stopColor="#E6D2C5" />
          <stop offset="0.2" stopColor="#FAEFE6" />
          <stop offset="0.5" stopColor="#FFFBF7" />
          <stop offset="0.8" stopColor="#F5E6DB" />
          <stop offset="1" stopColor="#DFC8BA" />
        </linearGradient>
        <radialGradient id={`${id}-topPink`} cx="0.45" cy="0.4" r="0.7">
          <stop offset="0" stopColor="#FFF4F6" />
          <stop offset="1" stopColor="#F2C6D2" />
        </radialGradient>
        <radialGradient id={`${id}-topCream`} cx="0.45" cy="0.4" r="0.7">
          <stop offset="0" stopColor="#FFFFFF" />
          <stop offset="1" stopColor="#F6E9DF" />
        </radialGradient>
        <linearGradient id={`${id}-band`} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#E7B3C2" />
          <stop offset="0.45" stopColor="#F8DCE3" />
          <stop offset="1" stopColor="#CF91A4" />
        </linearGradient>
        <linearGradient id={`${id}-stand`} x1="0" y1="0" x2="1" y2="0">
          <stop offset="0" stopColor="#E7DADB" />
          <stop offset="0.35" stopColor="#FFFFFF" />
          <stop offset="0.7" stopColor="#F5EDEC" />
          <stop offset="1" stopColor="#D9C6C9" />
        </linearGradient>
        <radialGradient id={`${id}-shadow`} cx="0.5" cy="0.5" r="0.5">
          <stop offset="0" stopColor="#9B6578" stopOpacity="0.28" />
          <stop offset="1" stopColor="#9B6578" stopOpacity="0" />
        </radialGradient>
        <radialGradient id={`${id}-flame`} cx="0.5" cy="0.7" r="0.6">
          <stop offset="0" stopColor="#FFFFFF" />
          <stop offset="0.35" stopColor="#FFF2C2" />
          <stop offset="0.75" stopColor="#FFC98C" />
          <stop offset="1" stopColor="#F4A07F" />
        </radialGradient>
        <radialGradient id={`${id}-glow`} cx="0.5" cy="0.5" r="0.5">
          <stop offset="0" stopColor="#FFEBC6" stopOpacity="0.95" />
          <stop offset="0.5" stopColor="#FFDCCB" stopOpacity="0.35" />
          <stop offset="1" stopColor="#FFDCCB" stopOpacity="0" />
        </radialGradient>
        <linearGradient id={`${id}-candle`} x1="0" y1="0" x2="1" y2="0">
          <stop offset="0" stopColor="#F1DCE1" />
          <stop offset="0.4" stopColor="#FFFFFF" />
          <stop offset="1" stopColor="#EBD2D8" />
        </linearGradient>
        <PearlDefs id={pearlId} />
      </defs>

      {/* floor shadow */}
      <ellipse cx="200" cy="446" rx="150" ry="14" fill={`url(#${id}-shadow)`} />

      {/* cake stand */}
      <path d="M168 404 C 176 420 166 432 150 438 L 250 438 C 234 432 224 420 232 404 Z" fill={`url(#${id}-stand)`} />
      <ellipse cx="200" cy="440" rx="58" ry="8" fill={`url(#${id}-stand)`} stroke="#E2CED2" strokeWidth="0.8" />
      <path d="M35 392 A165 24 0 0 0 365 392 L 365 398 A165 24 0 0 1 35 398 Z" fill="#E6D6D8" />
      <ellipse cx="200" cy="392" rx="165" ry="24" fill={`url(#${id}-stand)`} stroke="#E2CED2" strokeWidth="0.8" />
      <ellipse cx="200" cy="390" rx="150" ry="18" fill="#FFFFFF" opacity="0.55" />

      {/* bottom tier (pink) */}
      <path d="M70 264 L70 382 A130 22 0 0 0 330 382 L330 264 Z" fill={`url(#${id}-pink)`} />
      <ellipse cx="200" cy="264" rx="130" ry="22" fill={`url(#${id}-topPink)`} />
      <path d={dripPath(200, 264, 130, 22, BOTTOM_DRIPS)} fill="#FFF8F2" stroke="#EAD6CC" strokeWidth="0.6" />
      <path d="M86 300 C 90 330 92 350 96 372" fill="none" stroke="#fff" strokeOpacity="0.45" strokeWidth="5" strokeLinecap="round" />

      {/* satin band + bow */}
      <path d="M70 340 A130 22 0 0 0 330 340 L330 356 A130 22 0 0 1 70 356 Z" fill={`url(#${id}-band)`} />
      <path d="M72 344 A128 21 0 0 0 328 344" fill="none" stroke="#fff" strokeOpacity="0.55" strokeWidth="1.2" />
      <g transform="translate(200 369)">
        <BowArt scale={0.42} />
      </g>

      {/* pearls along the base */}
      {bottomPearls.map((p, i) => (
        <PearlDot key={`bp${i}`} cx={p.x} cy={p.y} r={4.2} fillId={pearlId} />
      ))}

      {/* top tier (cream) */}
      <path d="M125 174 L125 259 A75 13 0 0 0 275 259 L275 174 Z" fill={`url(#${id}-cream)`} />
      <ellipse cx="200" cy="174" rx="75" ry="13" fill={`url(#${id}-topCream)`} />
      <path d={dripPath(200, 174, 75, 13, TOP_DRIPS)} fill="#F6CFD9" stroke="#E7B3C2" strokeWidth="0.6" />
      <path d="M137 200 C 139 222 140 238 142 252" fill="none" stroke="#fff" strokeOpacity="0.7" strokeWidth="4" strokeLinecap="round" />
      {topPearls.map((p, i) => (
        <PearlDot key={`tp${i}`} cx={p.x} cy={p.y} r={3.4} fillId={pearlId} />
      ))}

      {/* cascading white roses */}
      <Leaf x={112} y={262} r={200} s={1.1} />
      <Leaf x={150} y={250} r={-30} s={0.9} />
      <Leaf x={92} y={312} r={160} s={0.9} />
      <Leaf x={270} y={262} r={-20} s={1} />
      <g transform="translate(140 252) scale(0.36)">
        <RoseArt tone="white" rotate={10} />
      </g>
      <g transform="translate(108 286) scale(0.28)">
        <RoseArt tone="cream" rotate={40} />
      </g>
      <g transform="translate(96 324) scale(0.22)">
        <RoseArt tone="blush" rotate={80} />
      </g>
      <g transform="translate(262 254) scale(0.25)">
        <RoseArt tone="blush" rotate={-20} />
      </g>
      <Blossom x={170} y={268} s={0.9} />
      <Blossom x={124} y={312} s={0.8} />
      <Blossom x={284} y={272} s={0.75} />
      <Blossom x={244} y={250} s={0.6} />

      {variant === 'hero' && (
        <g>
          {/* bouquet on top */}
          <Leaf x={168} y={164} r={200} s={1} />
          <Leaf x={236} y={160} r={-25} s={1} />
          <g transform="translate(222 160) scale(0.3)">
            <RoseArt tone="blush" rotate={30} />
          </g>
          <g transform="translate(182 158) scale(0.36)">
            <RoseArt tone="white" />
          </g>
          <g transform="translate(206 146) scale(0.26)">
            <RoseArt tone="cream" rotate={60} />
          </g>
          <Blossom x={160} y={150} s={0.7} />
          <Blossom x={244} y={146} s={0.65} />
          <PearlDot cx={232} cy={176} r={3.2} fillId={pearlId} />
          <PearlDot cx={164} cy={178} r={2.8} fillId={pearlId} />
        </g>
      )}

      {variant === 'wish' && (
        <g>
          {CANDLES.map((c, i) => {
            const top = c.base - c.h
            return (
              <g key={`candle-${i}`}>
                <rect x={c.x - 5.5} y={top} width="11" height={c.h} rx="2.5" fill={`url(#${id}-candle)`} />
                {/* spiral stripes */}
                {Array.from({ length: Math.floor(c.h / 10) }, (_, k) => (
                  <path
                    key={k}
                    d={`M ${c.x - 5.5} ${top + 8 + k * 10} L ${c.x + 5.5} ${top + 2 + k * 10} L ${c.x + 5.5} ${top + 5.5 + k * 10} L ${c.x - 5.5} ${top + 11.5 + k * 10} Z`}
                    fill="#EFB9C7"
                    opacity="0.9"
                  />
                ))}
                <rect x={c.x - 5.5} y={top} width="11" height={c.h} rx="2.5" fill="none" stroke="#E2C1C9" strokeWidth="0.6" />
                <path d={`M ${c.x} ${top} q 1.5 -3 0 -7`} fill="none" stroke="#7d5a63" strokeWidth="1.4" strokeLinecap="round" />

                <AnimatePresence>
                  {lit && (
                    <motion.g
                      key="flame"
                      initial={{ opacity: 0, scale: 0.3 }}
                      animate={{ opacity: 1, scale: 1 }}
                      exit={{ opacity: 0, scale: 0.2, y: -6, transition: { duration: reduce ? 0.2 : 0.35, delay: i * 0.08 } }}
                      transition={{ duration: reduce ? 0.2 : 0.45, delay: i * 0.12 }}
                      style={{ transformBox: 'fill-box', transformOrigin: '50% 100%' }}
                    >
                      <circle cx={c.x} cy={top - 18} r="30" fill={`url(#${id}-glow)`} className="flame-glow" />
                      <g transform={`translate(${c.x} ${top - 5})`}>
                        <path className={c.flameClass} d="M0 0 C -8 -6 -7 -19 0 -31 C 7 -19 8 -6 0 0 Z" fill={`url(#${id}-flame)`} />
                        <path className={c.flameClass} d="M0 -1 C -3 -4 -3 -10 0 -15 C 3 -10 3 -4 0 -1 Z" fill="#FFFFFF" opacity="0.9" />
                      </g>
                    </motion.g>
                  )}
                </AnimatePresence>

                {!lit && blowKey > 0 && !reduce && (
                  <g key={`smoke-${blowKey}`} transform={`translate(${c.x} ${top - 8})`}>
                    {[0, 1, 2].map((w) => (
                      <motion.path
                        key={w}
                        d="M0 0 C -6 -10 6 -20 0 -30 C -6 -40 6 -50 0 -60"
                        fill="none"
                        stroke="#CDB4BC"
                        strokeWidth="2.4"
                        strokeLinecap="round"
                        initial={{ opacity: 0, y: 0, x: 0, scale: 0.6 }}
                        animate={{ opacity: [0, 0.65, 0], y: -46, x: (w - 1) * 8, scale: 1.15 }}
                        transition={{ duration: 2.6, delay: w * 0.25 + i * 0.08, ease: 'easeOut' }}
                      />
                    ))}
                  </g>
                )}
              </g>
            )
          })}
        </g>
      )}
    </svg>
  )
}
