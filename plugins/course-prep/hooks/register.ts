import type { Register } from 'claude-code'
import { SONNET, activeNotePath, decideRoute } from './router.ts'

// The model this mod last routed the main conversation to, so a switch is
// logged once rather than on every step. A reload resets it, which only
// costs one extra log line.
let lastModel: string | null = null

async function readOrNull($: any, path: string): Promise<string | null> {
  try {
    const text = await $.fs.read(path)
    return typeof text === 'string' ? text : null
  } catch {
    return null
  }
}

export const register: Register = on => {
  on('turn.step', async function* ($, e, next) {
    // Subagents pick their own model in their definition.
    if (e.agentId !== undefined) return yield* next(e)

    const stateText = await readOrNull($, '.course-prep/state.json')
    if (stateText === null) return yield* next(e)

    const notePath = activeNotePath(stateText)
    const noteText = notePath ? await readOrNull($, notePath) : null
    const routerEnv = await $.env.get('COURSE_PREP_ROUTER')
    const route = decideRoute(stateText, noteText, { COURSE_PREP_ROUTER: routerEnv })

    if (route.model === null) return yield* next(e)

    if (route.model !== lastModel) {
      const label = route.model === SONNET ? 'Sonnet 5.5' : 'Opus 5.5'
      $.ui.log(`course-prep: → ${label} (${route.reason})`)
      lastModel = route.model
    }
    return yield* next({ ...e, model: route.model, effort: route.effort ?? e.effort })
  })
}
