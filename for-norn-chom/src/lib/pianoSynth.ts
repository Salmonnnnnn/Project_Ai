/**
 * "Little World" — an original, gentle piano piece generated live with the
 * Web Audio API. F major, ~72 BPM, 16-bar loop (melody + arpeggiated left hand).
 *
 * Scheduling uses the classic look-ahead pattern (setInterval + AudioContext
 * clock) so the loop never drifts. Every voice disconnects itself when it
 * ends, so no nodes leak.
 */

type Note = [midi: number | null, eighths: number]

const BPM = 72
const EIGHTH = 60 / BPM / 2 // seconds per eighth note
const STEPS_PER_BAR = 8

// MIDI helpers
const G4 = 67, A4 = 69, Bb4 = 70, C5 = 72, D5 = 74, E5 = 76, F5 = 77, G5 = 79, A5 = 81

/** Right hand — an original melody, one array per bar (each sums to 8 eighths). */
const MELODY: Note[][] = [
  // A section
  [[C5, 2], [A4, 1], [C5, 1], [F5, 3], [E5, 1]], // F
  [[D5, 2], [C5, 2], [G4, 4]], // C/E
  [[A4, 2], [D5, 1], [E5, 1], [F5, 2], [A5, 2]], // Dm
  [[G5, 3], [F5, 1], [D5, 4]], // Bb
  [[C5, 2], [A4, 1], [C5, 1], [F5, 3], [G5, 1]], // F
  [[A5, 2], [G5, 2], [E5, 2], [C5, 2]], // C/E
  [[D5, 2], [F5, 2], [E5, 1], [D5, 1], [C5, 2]], // Bb
  [[G4, 2], [C5, 2], [E5, 4]], // C
  // B section
  [[F5, 3], [E5, 1], [D5, 2], [A4, 2]], // Dm
  [[E5, 3], [D5, 1], [C5, 2], [A4, 2]], // Am
  [[Bb4, 2], [D5, 2], [F5, 3], [E5, 1]], // Bb
  [[F5, 2], [C5, 2], [A4, 4]], // F
  [[Bb4, 2], [D5, 2], [G5, 3], [F5, 1]], // Gm
  [[E5, 2], [C5, 2], [A5, 3], [G5, 1]], // Am
  [[F5, 2], [D5, 2], [Bb4, 2], [D5, 2]], // Bb
  [[G4, 2], [C5, 2], [E5, 3], [null, 1]], // C
]

/** Left hand — 4 arpeggio tones per bar (bass, 5th, octave, 10th). */
const CHORDS: number[][] = [
  [41, 48, 53, 57], // F
  [40, 48, 52, 55], // C/E
  [38, 45, 50, 53], // Dm
  [34, 41, 46, 50], // Bb
  [41, 48, 53, 57], // F
  [40, 48, 52, 55], // C/E
  [34, 41, 46, 50], // Bb
  [36, 43, 48, 52], // C
  [38, 45, 50, 53], // Dm
  [45, 52, 57, 60], // Am
  [34, 41, 46, 50], // Bb
  [41, 48, 53, 57], // F
  [43, 50, 55, 58], // Gm
  [45, 52, 57, 60], // Am
  [34, 41, 46, 50], // Bb
  [36, 43, 48, 52], // C
]

const ARP_PATTERN = [0, 1, 2, 3, 2, 1, 2, 1]
const TOTAL_STEPS = MELODY.length * STEPS_PER_BAR

interface ScheduledNote {
  midi: number
  len: number // in eighths
  vel: number
}

/** Pre-computed events keyed by step index. */
function buildScore(): ScheduledNote[][] {
  const score: ScheduledNote[][] = Array.from({ length: TOTAL_STEPS }, () => [])
  MELODY.forEach((bar, barIndex) => {
    let step = barIndex * STEPS_PER_BAR
    for (const [midi, len] of bar) {
      if (midi !== null) score[step].push({ midi, len: len + 0.6, vel: 0.24 })
      step += len
    }
  })
  CHORDS.forEach((tones, barIndex) => {
    ARP_PATTERN.forEach((toneIndex, i) => {
      const step = barIndex * STEPS_PER_BAR + i
      if (i === 0) {
        score[step].push({ midi: tones[0], len: 8, vel: 0.15 })
      } else {
        score[step].push({ midi: tones[toneIndex], len: 2.5, vel: i % 2 === 0 ? 0.085 : 0.07 })
      }
    })
  })
  return score
}

const midiToHz = (m: number) => 440 * Math.pow(2, (m - 69) / 12)

function createImpulse(ctx: BaseAudioContext, seconds: number, decay: number): AudioBuffer {
  const rate = ctx.sampleRate
  const length = Math.floor(rate * seconds)
  const buffer = ctx.createBuffer(2, length, rate)
  for (let ch = 0; ch < 2; ch++) {
    const data = buffer.getChannelData(ch)
    for (let i = 0; i < length; i++) {
      data[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / length, decay)
    }
  }
  return buffer
}

export class PianoSynth {
  readonly ctx: AudioContext
  private output: GainNode
  private bus: GainNode
  private score = buildScore()
  private timer: number | undefined
  private step = 0
  private nextTime = 0
  private running = false

  constructor(ctx: AudioContext, volume: number) {
    this.ctx = ctx
    this.output = ctx.createGain()
    this.output.gain.value = 0
    const compressor = ctx.createDynamicsCompressor()
    compressor.threshold.value = -18
    compressor.ratio.value = 3
    this.output.connect(compressor).connect(ctx.destination)

    // dry + reverb send
    this.bus = ctx.createGain()
    this.bus.gain.value = 0.9
    const tone = ctx.createBiquadFilter()
    tone.type = 'lowpass'
    tone.frequency.value = 5200
    tone.Q.value = 0.3
    this.bus.connect(tone)
    tone.connect(this.output)

    const reverb = ctx.createConvolver()
    reverb.buffer = createImpulse(ctx, 3.2, 2.6)
    const wet = ctx.createGain()
    wet.gain.value = 0.42
    tone.connect(reverb).connect(wet).connect(this.output)

    this.setVolume(volume, true)
  }

  setVolume(volume: number, immediate = false) {
    const v = Math.max(0, Math.min(1, volume)) * 0.9
    const g = this.output.gain
    const t = this.ctx.currentTime
    g.cancelScheduledValues(t)
    if (immediate) {
      g.setValueAtTime(0, t)
      g.linearRampToValueAtTime(v, t + 1.8) // soft fade-in
    } else {
      g.setTargetAtTime(v, t, 0.08)
    }
  }

  start() {
    if (this.running) return
    this.running = true
    this.nextTime = this.ctx.currentTime + 0.12
    this.timer = window.setInterval(() => this.schedule(), 40)
    this.schedule()
  }

  /** Stops scheduling and releases the master node. */
  dispose() {
    this.running = false
    window.clearInterval(this.timer)
    try {
      this.output.disconnect()
    } catch {
      /* already disconnected */
    }
  }

  private schedule() {
    if (!this.running || this.ctx.state !== 'running') return
    const now = this.ctx.currentTime
    // If the timer was throttled (e.g. background tab), skip ahead instead of bursting.
    if (this.nextTime < now - 0.05) this.nextTime = now + 0.05
    const horizon = now + 0.35
    while (this.nextTime < horizon) {
      for (const n of this.score[this.step]) {
        const humanize = (Math.random() - 0.5) * 0.012
        const vel = n.vel * (0.9 + Math.random() * 0.2)
        this.voice(n.midi, Math.max(now, this.nextTime + humanize), n.len * EIGHTH, vel)
      }
      this.step = (this.step + 1) % TOTAL_STEPS
      this.nextTime += EIGHTH
    }
  }

  /** A piano-like voice: layered partials, fast attack, exponential decay. */
  private voice(midi: number, t: number, dur: number, vel: number) {
    const ctx = this.ctx
    const f = midiToHz(midi)
    const end = t + dur + 1.4

    const filter = ctx.createBiquadFilter()
    filter.type = 'lowpass'
    filter.Q.value = 0.5
    filter.frequency.setValueAtTime(Math.min(f * 7, 7000), t)
    filter.frequency.exponentialRampToValueAtTime(Math.max(f * 1.6, 300), t + 1.2)

    const amp = ctx.createGain()
    amp.gain.setValueAtTime(0.0001, t)
    amp.gain.linearRampToValueAtTime(vel, t + 0.006)
    amp.gain.exponentialRampToValueAtTime(vel * 0.38, t + 0.28)
    amp.gain.exponentialRampToValueAtTime(vel * 0.16, t + Math.max(0.3, dur))
    amp.gain.exponentialRampToValueAtTime(0.0001, end)

    filter.connect(amp).connect(this.bus)

    const partials: Array<[OscillatorType, number, number, number]> = [
      // type, ratio, level, decay seconds
      ['triangle', 1, 1, 6],
      ['sine', 2, 0.42, 1.6],
      ['sine', 3, 0.16, 0.7],
      ['sine', 4.01, 0.08, 0.25],
    ]

    const nodes: AudioNode[] = [filter, amp]
    partials.forEach(([type, ratio, level, decay], i) => {
      const osc = ctx.createOscillator()
      osc.type = type
      osc.frequency.value = f * ratio
      osc.detune.value = i === 0 ? 0 : (Math.random() - 0.5) * 6
      const g = ctx.createGain()
      g.gain.setValueAtTime(level, t)
      g.gain.exponentialRampToValueAtTime(Math.max(level * 0.02, 0.0001), t + decay)
      osc.connect(g).connect(filter)
      osc.start(t)
      osc.stop(end)
      nodes.push(osc, g)
      if (i === 0) {
        osc.onended = () => {
          for (const node of nodes) {
            try {
              node.disconnect()
            } catch {
              /* ignore */
            }
          }
        }
      }
    })
  }
}

export function getAudioContextCtor(): typeof AudioContext | undefined {
  if (typeof window === 'undefined') return undefined
  const w = window as unknown as { AudioContext?: typeof AudioContext; webkitAudioContext?: typeof AudioContext }
  return w.AudioContext ?? w.webkitAudioContext
}
