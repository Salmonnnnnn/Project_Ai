import { useEffect, useState } from 'react'
import { AnimatePresence, motion, useReducedMotion } from 'motion/react'
import { BirthdayCake } from './components/BirthdayCake'
import { BirthdayHero } from './components/BirthdayHero'
import { EnvelopeLetter } from './components/EnvelopeLetter'
import { FinalSurprise } from './components/FinalSurprise'
import { GiftBox } from './components/GiftBox'
import { MusicPlayer } from './components/MusicPlayer'
import { MusicProvider } from './components/MusicProvider'
import { WelcomeSection } from './components/WelcomeSection'
import { useMusic } from './hooks/useMusic'

const EASE = [0.22, 1, 0.36, 1] as const

function BirthdayExperience() {
  const { start } = useMusic()
  const reduce = useReducedMotion()
  const [hasEntered, setHasEntered] = useState(false)
  const [replayKey, setReplayKey] = useState(0)

  useEffect(() => {
    if (typeof window !== 'undefined' && 'scrollRestoration' in window.history) {
      window.history.scrollRestoration = 'manual'
    }
  }, [])

  const handleEnter = () => {
    // Trigger audio synchronously inside the click gesture for iOS Safari unlock.
    start()
    setHasEntered(true)
  }

  const handleReplay = () => {
    setReplayKey((k) => k + 1)
    setHasEntered(false)
  }

  return (
    <>
      <main className="relative min-h-screen-safe overflow-x-clip">
        <AnimatePresence
          mode="wait"
          onExitComplete={() => {
            window.scrollTo({ top: 0, left: 0, behavior: 'auto' })
          }}
        >
          {!hasEntered ? (
            <motion.div
              key={`welcome-${replayKey}`}
              initial={replayKey === 0 ? false : { opacity: 0, scale: reduce ? 1 : 0.985 }}
              animate={{ opacity: 1, scale: 1 }}
              exit={reduce ? { opacity: 0 } : { opacity: 0, scale: 1.025 }}
              transition={{ duration: reduce ? 0.25 : 0.7, ease: EASE }}
            >
              <WelcomeSection onEnter={handleEnter} />
            </motion.div>
          ) : (
            <motion.div
              key={`journey-${replayKey}`}
              initial={reduce ? { opacity: 0 } : { opacity: 0, scale: 0.985 }}
              animate={{ opacity: 1, scale: 1 }}
              exit={reduce ? { opacity: 0 } : { opacity: 0, scale: 0.99 }}
              transition={{ duration: reduce ? 0.25 : 0.8, ease: EASE }}
            >
              <BirthdayHero />
              <BirthdayCake />
              <GiftBox />
              <EnvelopeLetter />
              <FinalSurprise onReplay={handleReplay} />
            </motion.div>
          )}
        </AnimatePresence>
      </main>

      <MusicPlayer visible={hasEntered} />
    </>
  )
}

export default function App() {
  return (
    <MusicProvider>
      <BirthdayExperience />
    </MusicProvider>
  )
}
