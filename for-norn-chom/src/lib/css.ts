import type { CSSProperties } from 'react'

/** Typed helper for CSS custom properties, e.g. vars({ '--dur': '9s' }). */
export function vars(v: Record<string, string | number>, extra?: CSSProperties): CSSProperties {
  return { ...(v as unknown as CSSProperties), ...extra }
}
