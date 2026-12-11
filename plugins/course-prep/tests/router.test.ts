import { expect, test } from 'claude-code/testing'
import { OPUS, SONNET, activeNotePath, decideRoute, parsePhase } from '../hooks/router.ts'

const NOTE = (phase: string) => `---\ntopic: Module 2\nphase: ${phase}\nnodes: []\n---\n\n# Module 2\n`
const STATE = JSON.stringify({ router: true, active_note: '/w/Vault/Module 2.md' })

// ---- pure logic ----------------------------------------------------------

test('parsePhase reads phase from leading frontmatter', async () => {
  expect(parsePhase(NOTE('teach'))).toBe('teach')
  expect(parsePhase('---\nphase: Plan\n---\n')).toBe('plan')
})

test('parsePhase is null without frontmatter', async () => {
  expect(parsePhase('# Just a heading\nphase: teach\n')).toBe(null)
  expect(parsePhase(null)).toBe(null)
})

test('activeNotePath reads active_note, null when absent or corrupt', async () => {
  expect(activeNotePath(STATE)).toBe('/w/Vault/Module 2.md')
  expect(activeNotePath(JSON.stringify({ router: true }))).toBe(null)
  expect(activeNotePath('{not json')).toBe(null)
  expect(activeNotePath(null)).toBe(null)
})

test('not a course workspace passes through', async () => {
  expect(decideRoute(null, null).model).toBe(null)
})

test('router false passes through', async () => {
  expect(decideRoute(JSON.stringify({ router: false, active_note: '/n.md' }), NOTE('teach')).model).toBe(null)
})

test('COURSE_PREP_ROUTER=off passes through', async () => {
  expect(decideRoute(STATE, NOTE('teach'), { COURSE_PREP_ROUTER: 'off' }).model).toBe(null)
})

test('corrupt state routes to Opus', async () => {
  expect(decideRoute('{not json', NOTE('teach')).model).toBe(OPUS)
})

test('missing note routes to Opus', async () => {
  expect(decideRoute(STATE, null).model).toBe(OPUS)
})

test('no frontmatter routes to Opus', async () => {
  expect(decideRoute(STATE, '# Module 2\n').model).toBe(OPUS)
})

test('teach phase routes to Sonnet', async () => {
  expect(decideRoute(STATE, NOTE('teach')).model).toBe(SONNET)
})

test('every other phase routes to Opus', async () => {
  for (const phase of ['objective', 'probe', 'plan', 'exit', 'done', 'weird']) {
    expect(decideRoute(STATE, NOTE(phase)).model).toBe(OPUS)
  }
})

test('a routed step asks for high effort', async () => {
  expect(decideRoute(STATE, NOTE('teach')).effort).toBe('high')
  expect(decideRoute(STATE, NOTE('plan')).effort).toBe('high')
  expect(decideRoute(null, null).effort).toBe(null)
})

// ---- the hook, through the engine ----------------------------------------

type Seen = { model?: string; effort?: unknown }

function stubStep(on: any, seen: Seen) {
  on('turn.step', async function* (_$: unknown, e: any) {
    seen.model = e.model
    seen.effort = e.effort
    yield { kind: 'text', index: 0, text: 'ok' }
    return { turnId: e.turnId, index: e.index, answer: 'ok', toolUses: [], stopReason: 'end_turn', usage: null }
  })
}

function stubFiles(on: any, files: Record<string, string>) {
  on('fs.read', (_$: unknown, e: any) => {
    const key = Object.keys(files).find(k => e.path === k || e.path.endsWith('/' + k))
    if (key === undefined) throw new Error('ENOENT: ' + e.path)
    return { value: files[key] }
  })
  on('env.get', () => ({ value: undefined }))
}

async function runStep($: any, extra: Record<string, unknown> = {}) {
  const stream = $.turn.step({ turnId: 't', index: 0, model: OPUS, messageCount: 1, ...extra })
  let step = await stream.next()
  while (step.done !== true) step = await stream.next()
  return step.value
}

test('hook sends a teach-phase step to Sonnet at high effort', async ($, on) => {
  const seen: Seen = {}
  stubFiles(on, { '.course-prep/state.json': STATE, '/w/Vault/Module 2.md': NOTE('teach') })
  stubStep(on, seen)
  await runStep($)
  expect(seen.model).toBe(SONNET)
  expect(seen.effort).toBe('high')
})

test('hook leaves subagent steps alone', async ($, on) => {
  const seen: Seen = {}
  stubFiles(on, { '.course-prep/state.json': STATE, '/w/Vault/Module 2.md': NOTE('teach') })
  stubStep(on, seen)
  await runStep($, { agentId: 'a1', effort: 'medium' })
  expect(seen.model).toBe(OPUS)
  expect(seen.effort).toBe('medium')
})

test('hook passes through outside a course workspace', async ($, on) => {
  const seen: Seen = {}
  stubFiles(on, {})
  stubStep(on, seen)
  await runStep($, { model: 'claude-haiku-5-5' })
  expect(seen.model).toBe('claude-haiku-5-5')
})
