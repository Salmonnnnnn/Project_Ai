import { useId } from 'react'

/** A unique, CSS-url-safe id for SVG gradients (one per component instance). */
export function useSvgId(prefix: string): string {
  const raw = useId()
  return `${prefix}-${raw.replace(/[^a-zA-Z0-9_-]/g, '')}`
}
