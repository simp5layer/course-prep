// Pure routing logic for the course-prep phase router.
// Opus 5.5 does the planning-type phases; Sonnet 5.5 does the teaching.

export const OPUS = 'claude-opus-5-5'
export const SONNET = 'claude-sonnet-5-5'
export const EFFORT = 'high'

export type Route = { model: string | null; effort: typeof EFFORT | null; reason: string }

/** The `phase:` value of a note's leading YAML frontmatter, lower-cased. */
export function parsePhase(noteText: string | null): string | null {
  if (noteText == null) return null
  const block = /^---\r?\n([\s\S]*?)\r?\n---/.exec(noteText)
  if (!block) return null
  const phase = /^phase:\s*["']?([A-Za-z0-9_-]+)/m.exec(block[1])
  return phase ? phase[1].toLowerCase() : null
}

function parseState(stateText: string | null): Record<string, unknown> | null | 'corrupt' {
  if (stateText == null) return null
  try {
    const value = JSON.parse(stateText)
    return value && typeof value === 'object' ? value : 'corrupt'
  } catch {
    return 'corrupt'
  }
}

/** The active lesson note's path from `.course-prep/state.json`, or null. */
export function activeNotePath(stateText: string | null): string | null {
  const state = parseState(stateText)
  if (state === null || state === 'corrupt') return null
  const note = state.active_note
  return typeof note === 'string' && note !== '' ? note : null
}

/** Which model a main-conversation step should use. `model: null` = leave it alone. */
export function decideRoute(
  stateText: string | null,
  noteText: string | null,
  env: Record<string, string | undefined> = {},
): Route {
  const state = parseState(stateText)
  if (state === null) return { model: null, effort: null, reason: 'not a course workspace' }
  if (env.COURSE_PREP_ROUTER === 'off') return { model: null, effort: null, reason: 'off (environment)' }
  if (state !== 'corrupt' && state.router === false) return { model: null, effort: null, reason: 'off (state.json)' }
  if (state === 'corrupt') return { model: OPUS, effort: EFFORT, reason: 'state unreadable' }
  const phase = parsePhase(noteText)
  if (phase === 'teach') return { model: SONNET, effort: EFFORT, reason: 'teach' }
  return { model: OPUS, effort: EFFORT, reason: phase ?? 'setup' }
}
