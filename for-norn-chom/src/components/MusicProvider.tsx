import { useCallback, useEffect, useMemo, useRef, useState, type ReactNode } from 'react'
import { MusicContext, type MusicApi, type MusicSource, type MusicStatus } from '../hooks/useMusic'
import { PianoSynth, getAudioContextCtor } from '../lib/pianoSynth'

const MUSIC_MANIFEST = `${import.meta.env.BASE_URL}music/manifest.json`
const DEFAULT_VOLUME = 0.6

type FileState = 'checking' | 'yes' | 'no'

interface MusicManifest {
  file?: string | null
}

/**
 * Owns all audio. Lives at the app root, so it never unmounts while scrolling.
 * - Reads music/manifest.json (always 200 on static hosts — zero 404s).
 * - If manifest.file points to a valid audio file → HTMLAudioElement loop.
 * - Otherwise → original Web Audio piano synth (see lib/pianoSynth.ts).
 * No sound is ever produced before `start()` is called from the ENTER click.
 */
export function MusicProvider({ children }: { children: ReactNode }) {
  const [status, setStatusState] = useState<MusicStatus>('idle')
  const [source, setSource] = useState<MusicSource>(null)
  const [volume, setVolumeState] = useState(DEFAULT_VOLUME)
  const [started, setStarted] = useState(false)

  const statusRef = useRef<MusicStatus>('idle')
  const sourceRef = useRef<MusicSource>(null)
  const volumeRef = useRef(DEFAULT_VOLUME)
  const fileRef = useRef<FileState>('checking')
  const audioElRef = useRef<HTMLAudioElement | null>(null)
  const ctxRef = useRef<AudioContext | null>(null)
  const synthRef = useRef<PianoSynth | null>(null)
  const userPausedRef = useRef(false)
  const hiddenPausedRef = useRef(false)

  const setStatus = useCallback((s: MusicStatus) => {
    statusRef.current = s
    setStatusState(s)
  }, [])

  const setSrc = useCallback((s: MusicSource) => {
    sourceRef.current = s
    setSource(s)
  }, [])

  // Detect an optional real music file via manifest.json (avoids 404s on GitHub Pages & Vercel).
  useEffect(() => {
    const controller = new AbortController()

    const detectMusicFile = async () => {
      try {
        const manifestRes = await fetch(MUSIC_MANIFEST, {
          method: 'GET',
          signal: controller.signal,
          cache: 'no-store',
        })
        if (!manifestRes.ok || controller.signal.aborted) {
          fileRef.current = 'no'
          return
        }

        const data = (await manifestRes.json()) as MusicManifest | null
        if (controller.signal.aborted) return

        const configuredFile = typeof data?.file === 'string' ? data.file.trim() : ''
        if (configuredFile.length === 0) {
          fileRef.current = 'no'
          return
        }

        const resolvedUrl = `${import.meta.env.BASE_URL}music/${configuredFile.replace(/^\/+/, '')}`
        const headRes = await fetch(resolvedUrl, {
          method: 'HEAD',
          signal: controller.signal,
          cache: 'no-store',
        })
        if (controller.signal.aborted) return

        const type = headRes.headers.get('content-type') ?? ''
        if (headRes.ok && /audio|mpeg|octet-stream/i.test(type) && !/html/i.test(type)) {
          const el = new Audio(resolvedUrl)
          el.loop = true
          el.preload = 'auto'
          el.volume = volumeRef.current
          el.addEventListener('waiting', () => {
            if (sourceRef.current === 'file' && statusRef.current === 'playing') setStatus('loading')
          })
          el.addEventListener('playing', () => {
            if (sourceRef.current === 'file' && !userPausedRef.current) setStatus('playing')
          })
          audioElRef.current = el
          fileRef.current = 'yes'
        } else {
          fileRef.current = 'no'
        }
      } catch {
        if (controller.signal.aborted) return
        fileRef.current = 'no'
      } finally {
        if (!controller.signal.aborted && fileRef.current === 'no' && !getAudioContextCtor()) {
          setStatus('unavailable')
        }
      }
    }

    void detectMusicFile()

    return () => {
      controller.abort()
      audioElRef.current?.pause()
      audioElRef.current = null
      synthRef.current?.dispose()
      synthRef.current = null
      ctxRef.current?.close().catch(() => undefined)
      ctxRef.current = null
    }
  }, [setStatus])

  /** Create/resume the AudioContext synchronously (inside the gesture — iOS Safari). */
  const ensureContext = useCallback((): AudioContext | null => {
    if (ctxRef.current) return ctxRef.current
    const Ctor = getAudioContextCtor()
    if (!Ctor) return null
    try {
      // Safari 17+: let Web Audio play even when the ringer switch is on silent.
      const nav = navigator as Navigator & { audioSession?: { type: string } }
      if (nav.audioSession) nav.audioSession.type = 'playback'
    } catch {
      /* not supported */
    }
    try {
      ctxRef.current = new Ctor()
    } catch {
      return null
    }
    return ctxRef.current
  }, [])

  const startSynth = useCallback(() => {
    const ctx = ensureContext()
    if (!ctx) {
      setSrc(null)
      setStatus('unavailable')
      return
    }
    if (!synthRef.current) {
      synthRef.current = new PianoSynth(ctx, volumeRef.current)
      synthRef.current.start()
    }
    setSrc('synth')
    if (ctx.state === 'running') {
      setStatus('playing')
    } else {
      setStatus('loading')
      ctx
        .resume()
        .then(() => {
          if (!userPausedRef.current) setStatus('playing')
        })
        .catch(() => setStatus('paused'))
    }
  }, [ensureContext, setSrc, setStatus])

  const resume = useCallback(() => {
    userPausedRef.current = false
    if (sourceRef.current === 'file' && audioElRef.current) {
      setStatus('loading')
      audioElRef.current
        .play()
        .then(() => setStatus('playing'))
        .catch(() => setStatus('paused'))
    } else if (ctxRef.current) {
      const ctx = ctxRef.current
      ctx
        .resume()
        .then(() => setStatus('playing'))
        .catch(() => setStatus('paused'))
      if (ctx.state === 'running') setStatus('playing')
    }
  }, [setStatus])

  const pause = useCallback(() => {
    if (sourceRef.current === 'file') audioElRef.current?.pause()
    else ctxRef.current?.suspend().catch(() => undefined)
    setStatus('paused')
  }, [setStatus])

  const start = useCallback(() => {
    if (statusRef.current === 'unavailable') return
    if (sourceRef.current) {
      // Already started (e.g. after "Replay") — just make sure it's playing.
      if (statusRef.current === 'paused') resume()
      return
    }
    setStarted(true)
    userPausedRef.current = false

    const el = audioElRef.current
    if (fileRef.current === 'yes' && el) {
      setSrc('file')
      setStatus('loading')
      el.volume = volumeRef.current
      el.play()
        .then(() => {
          if (!userPausedRef.current) setStatus('playing')
          // The file is playing, so the unlocked Web Audio context can rest.
          ctxRef.current?.suspend().catch(() => undefined)
        })
        .catch(() => {
          // Couldn't play the file — fall back to the original synth.
          audioElRef.current = null
          fileRef.current = 'no'
          setSrc(null)
          startSynth()
        })
      // Unlock Web Audio in the same gesture in case we need the fallback.
      const ctx = ensureContext()
      ctx?.resume().catch(() => undefined)
      return
    }
    startSynth()
  }, [ensureContext, resume, setSrc, setStatus, startSynth])

  const toggle = useCallback(() => {
    const s = statusRef.current
    if (s === 'unavailable') return
    if (!sourceRef.current) {
      start()
      return
    }
    if (s === 'playing' || s === 'loading') {
      userPausedRef.current = true
      pause()
    } else {
      resume()
    }
  }, [pause, resume, start])

  const setVolume = useCallback((v: number) => {
    const clamped = Math.max(0, Math.min(1, v))
    volumeRef.current = clamped
    setVolumeState(clamped)
    synthRef.current?.setVolume(clamped)
    if (audioElRef.current) audioElRef.current.volume = clamped
  }, [])

  // Gently pause while the tab is hidden; resume on return (unless the user paused).
  useEffect(() => {
    const onVisibility = () => {
      if (!sourceRef.current) return
      if (document.hidden) {
        if (statusRef.current === 'playing' || statusRef.current === 'loading') {
          hiddenPausedRef.current = true
          pause()
        }
      } else if (hiddenPausedRef.current) {
        hiddenPausedRef.current = false
        if (!userPausedRef.current) resume()
      }
    }
    document.addEventListener('visibilitychange', onVisibility)
    return () => document.removeEventListener('visibilitychange', onVisibility)
  }, [pause, resume])

  const api = useMemo<MusicApi>(
    () => ({ status, source, volume, started, start, toggle, setVolume }),
    [status, source, volume, started, start, toggle, setVolume],
  )

  return <MusicContext.Provider value={api}>{children}</MusicContext.Provider>
}
