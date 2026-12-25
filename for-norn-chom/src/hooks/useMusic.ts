import { createContext, useContext } from 'react'

export type MusicStatus = 'idle' | 'loading' | 'playing' | 'paused' | 'unavailable'
export type MusicSource = 'synth' | 'file' | null

export interface MusicApi {
  status: MusicStatus
  source: MusicSource
  volume: number
  /** Whether music has been started at least once (after the ENTER click). */
  started: boolean
  /** Must be called synchronously inside a user gesture (click). Idempotent. */
  start: () => void
  toggle: () => void
  setVolume: (v: number) => void
}

export const MusicContext = createContext<MusicApi | null>(null)

export function useMusic(): MusicApi {
  const ctx = useContext(MusicContext)
  if (!ctx) throw new Error('useMusic must be used inside <MusicProvider>')
  return ctx
}
