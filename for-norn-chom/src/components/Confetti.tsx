import { useEffect, useRef, useState } from 'react'
import { createPortal } from 'react-dom'
import { useReducedMotion } from 'motion/react'

interface ConfettiProps {
  /** Increment to fire a new burst. 0 = idle. */
  fireKey: number
  /** Burst origin in viewport fractions (0..1). Defaults to upper centre. */
  origin?: { x: number; y: number }
  count?: number
  /** 'burst' explodes from origin; 'rain' drifts down from the top. */
  mode?: 'burst' | 'rain'
}

interface Piece {
  x: number
  y: number
  vx: number
  vy: number
  rot: number
  vr: number
  w: number
  h: number
  color: string
  shape: 'rect' | 'circle' | 'heart'
  wobble: number
  life: number
}

const COLORS = ['#F7DDE5', '#EDB9C7', '#D7A9B5', '#FFFFFF', '#F3D9B9', '#C98A9D', '#FCEEF0']
const DURATION = 4200

function drawHeart(ctx: CanvasRenderingContext2D, s: number) {
  ctx.beginPath()
  ctx.moveTo(0, s * 0.3)
  ctx.bezierCurveTo(-s, -s * 0.35, -s * 0.45, -s, 0, -s * 0.45)
  ctx.bezierCurveTo(s * 0.45, -s, s, -s * 0.35, 0, s * 0.3)
  ctx.fill()
}

/**
 * Lightweight canvas confetti. Mounts a fixed canvas only while a burst is
 * running, then removes itself. Skipped entirely for reduced-motion users.
 */
export function Confetti({ fireKey, origin = { x: 0.5, y: 0.35 }, count = 120, mode = 'burst' }: ConfettiProps) {
  const reduce = useReducedMotion()
  const [active, setActive] = useState(0)
  const canvasRef = useRef<HTMLCanvasElement | null>(null)
  const originRef = useRef(origin)
  originRef.current = origin

  useEffect(() => {
    if (fireKey > 0 && !reduce) setActive(fireKey)
  }, [fireKey, reduce])

  useEffect(() => {
    if (!active) return
    const canvas = canvasRef.current
    const ctx = canvas?.getContext('2d')
    if (!canvas || !ctx) return

    const dpr = Math.min(window.devicePixelRatio || 1, 2)
    let width = window.innerWidth
    let height = window.innerHeight
    const resize = () => {
      width = window.innerWidth
      height = window.innerHeight
      canvas.width = Math.floor(width * dpr)
      canvas.height = Math.floor(height * dpr)
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0)
    }
    resize()
    window.addEventListener('resize', resize)

    const n = width < 640 ? Math.round(count * 0.6) : count
    const { x: ox, y: oy } = originRef.current
    const pieces: Piece[] = Array.from({ length: n }, () => {
      const shapeRoll = Math.random()
      const shape: Piece['shape'] = shapeRoll < 0.55 ? 'rect' : shapeRoll < 0.85 ? 'circle' : 'heart'
      if (mode === 'rain') {
        return {
          x: Math.random() * width,
          y: -20 - Math.random() * height * 0.6,
          vx: (Math.random() - 0.5) * 1.2,
          vy: 1.2 + Math.random() * 2,
          rot: Math.random() * Math.PI,
          vr: (Math.random() - 0.5) * 0.2,
          w: 5 + Math.random() * 6,
          h: 3 + Math.random() * 4,
          color: COLORS[Math.floor(Math.random() * COLORS.length)],
          shape,
          wobble: Math.random() * Math.PI * 2,
          life: 1,
        }
      }
      const angle = -Math.PI / 2 + (Math.random() - 0.5) * Math.PI * 1.1
      const speed = 6 + Math.random() * 9
      return {
        x: ox * width,
        y: oy * height,
        vx: Math.cos(angle) * speed,
        vy: Math.sin(angle) * speed,
        rot: Math.random() * Math.PI,
        vr: (Math.random() - 0.5) * 0.3,
        w: 5 + Math.random() * 6,
        h: 3 + Math.random() * 4,
        color: COLORS[Math.floor(Math.random() * COLORS.length)],
        shape,
        wobble: Math.random() * Math.PI * 2,
        life: 1,
      }
    })

    let raf = 0
    const startTime = performance.now()
    let last = startTime
    const frame = (now: number) => {
      const dt = Math.min(2, (now - last) / 16.67)
      last = now
      const elapsed = now - startTime
      ctx.clearRect(0, 0, width, height)
      for (const p of pieces) {
        p.vy += 0.16 * dt
        p.vx *= Math.pow(0.985, dt)
        p.vy *= Math.pow(0.985, dt)
        p.wobble += 0.08 * dt
        p.x += (p.vx + Math.sin(p.wobble) * 0.6) * dt
        p.y += p.vy * dt
        p.rot += p.vr * dt
        if (elapsed > DURATION - 1200) p.life = Math.max(0, (DURATION - elapsed) / 1200)
        if (p.y > height + 30) continue
        ctx.save()
        ctx.globalAlpha = p.life
        ctx.translate(p.x, p.y)
        ctx.rotate(p.rot)
        ctx.fillStyle = p.color
        if (p.shape === 'rect') {
          ctx.fillRect(-p.w / 2, -p.h / 2, p.w, p.h * Math.abs(Math.cos(p.wobble)) + 0.5)
        } else if (p.shape === 'circle') {
          ctx.beginPath()
          ctx.arc(0, 0, p.h / 2 + 0.6, 0, Math.PI * 2)
          ctx.fill()
        } else {
          drawHeart(ctx, p.w * 0.9)
        }
        ctx.restore()
      }
      if (elapsed < DURATION) {
        raf = requestAnimationFrame(frame)
      } else {
        setActive(0)
      }
    }
    raf = requestAnimationFrame(frame)

    return () => {
      cancelAnimationFrame(raf)
      window.removeEventListener('resize', resize)
    }
  }, [active, count, mode])

  if (!active || reduce || typeof document === 'undefined') return null

  return createPortal(
    <canvas
      key={active}
      ref={canvasRef}
      aria-hidden="true"
      style={{ position: 'fixed', inset: 0, width: '100%', height: '100%', pointerEvents: 'none', zIndex: 60 }}
    />,
    document.body,
  )
}
