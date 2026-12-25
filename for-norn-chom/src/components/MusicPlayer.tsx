import { useRef } from 'react'
import { AnimatePresence, motion, useReducedMotion } from 'motion/react'
import { Pause, Play, Volume1, Volume2, VolumeX } from 'lucide-react'
import { content } from '../content'
import { useMusic } from '../hooks/useMusic'
import { vars } from '../lib/css'

interface MusicPlayerProps {
  /** Becomes true after the user clicks ENTER THE SURPRISE. */
  visible: boolean
}

/**
 * Persistent floating luxury glass music controller.
 * Mounted at the app root so playback never resets across section transitions.
 */
export function MusicPlayer({ visible }: MusicPlayerProps) {
  const { status, source, volume, started, toggle, setVolume } = useMusic()
  const reduce = useReducedMotion()
  const lastVolumeRef = useRef(volume > 0 ? volume : 0.6)
  const c = content.music

  const show = visible || started
  const unavailable = status === 'unavailable'
  const isPlaying = status === 'playing'
  const isActive = status === 'playing' || status === 'loading'
  const pct = Math.round(volume * 100)

  const statusLabel =
    status === 'playing'
      ? source === 'file'
        ? c.playingFile
        : c.playing
      : status === 'loading'
        ? c.loading
        : status === 'paused'
          ? c.paused
          : status === 'unavailable'
            ? c.unavailable
            : c.idle

  const handleMuteToggle = () => {
    if (unavailable) return
    if (volume > 0) {
      lastVolumeRef.current = volume
      setVolume(0)
    } else {
      setVolume(lastVolumeRef.current > 0 ? lastVolumeRef.current : 0.6)
    }
  }

  const VolumeIcon = volume === 0 || unavailable ? VolumeX : volume < 0.5 ? Volume1 : Volume2

  return (
    <AnimatePresence>
      {show && (
        <motion.aside
          key="music-player"
          aria-label="Background music player"
          className="glass fixed z-40 flex max-w-[calc(100vw-1.5rem)] items-center gap-1.5 rounded-full py-1.5 pr-3 pl-1.5 sm:gap-2 sm:pr-4"
          style={{
            right: 'max(0.75rem, env(safe-area-inset-right))',
            bottom: 'max(0.75rem, env(safe-area-inset-bottom))',
          }}
          initial={reduce ? { opacity: 0 } : { opacity: 0, y: 18, scale: 0.96 }}
          animate={{ opacity: 1, y: 0, scale: 1 }}
          exit={{ opacity: 0, y: reduce ? 0 : 12 }}
          transition={{ duration: reduce ? 0.25 : 0.65, ease: [0.22, 1, 0.36, 1] }}
        >
          {/* Play / Pause toggle (>= 44x44px touch target) */}
          <button
            type="button"
            onClick={toggle}
            disabled={unavailable}
            aria-label={isActive ? c.pause : c.play}
            aria-pressed={isActive}
            className="inline-flex h-11 w-11 shrink-0 cursor-pointer items-center justify-center rounded-full border border-rose-dust/35 bg-gradient-to-b from-white via-blush to-pink text-rose-text shadow-[0_6px_16px_-6px_rgba(155,101,120,0.45)] transition-transform active:scale-95 disabled:cursor-not-allowed disabled:opacity-45"
          >
            {isActive ? (
              <Pause size={16} strokeWidth={1.75} aria-hidden="true" />
            ) : (
              <Play size={16} strokeWidth={1.75} className="translate-x-[1px]" aria-hidden="true" />
            )}
          </button>

          {/* Animated equalizer + honest status */}
          <div className="flex min-w-0 items-center gap-2 pl-1">
            <div
              className={`flex h-3.5 shrink-0 items-end gap-[2.5px] ${isPlaying ? 'eq-on' : ''}`}
              aria-hidden="true"
            >
              <span className="eq-bar h-full" />
              <span className="eq-bar h-full" />
              <span className="eq-bar h-full" />
              <span className="eq-bar h-full" />
            </div>
            <span
              className="max-w-[104px] truncate text-[0.63rem] font-medium tracking-[0.14em] text-rose-text uppercase sm:max-w-[155px] sm:text-[0.66rem]"
              lang="en"
              aria-live="polite"
            >
              {statusLabel}
            </span>
          </div>

          <span className="mx-0.5 h-5 w-px shrink-0 bg-rose-dust/30" aria-hidden="true" />

          {/* Mute toggle (>= 44x44px touch target) + Volume slider */}
          <div className="flex shrink-0 items-center">
            <button
              type="button"
              onClick={handleMuteToggle}
              disabled={unavailable}
              aria-label={volume === 0 ? 'Unmute music' : 'Mute music'}
              className="inline-flex h-11 w-11 shrink-0 cursor-pointer items-center justify-center rounded-full text-rose-text/85 transition-colors hover:bg-pink/50 hover:text-rose-text disabled:cursor-not-allowed disabled:opacity-40"
            >
              <VolumeIcon size={16} strokeWidth={1.65} aria-hidden="true" />
            </button>
            <div className="flex min-h-[44px] items-center">
              <input
                type="range"
                min={0}
                max={100}
                step={1}
                value={pct}
                disabled={unavailable}
                aria-label={c.volume}
                onChange={(e) => {
                  const next = Number(e.target.value) / 100
                  if (next > 0) lastVolumeRef.current = next
                  setVolume(next)
                }}
                className="volume-range w-14 sm:w-20"
                style={vars({ '--fill': `${pct}%` })}
              />
            </div>
          </div>
        </motion.aside>
      )}
    </AnimatePresence>
  )
}
