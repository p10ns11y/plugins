// Warn when a new or changed SKILL.md has a numbered step with no Why: line.
// Usage: node scripts/ci/check-skill-why.mjs <base-sha> [head-sha]
// Exit 0 always, including when it prints warnings.

import { execFileSync } from 'node:child_process'
import { fileURLToPath } from 'node:url'

const STEP = /^[ \t]*\d+\.\s+\S/
const WHY = /^[ \t]*Why:/

export function skillPaths(paths) {
  return paths.filter((path) => path === 'SKILL.md' || path.endsWith('/SKILL.md'))
}

function blankFences(text) {
  return text.replace(/```[\s\S]*?```|~~~[\s\S]*?~~~/g, (block) => block.replace(/[^\n]/g, ''))
}

export function stepWarnings(text) {
  const lines = blankFences(text).split('\n')
  const steps = []
  for (let i = 0; i < lines.length; i++) {
    if (STEP.test(lines[i])) steps.push(i)
  }
  const found = []
  for (let s = 0; s < steps.length; s++) {
    const start = steps[s] + 1
    const end = s + 1 < steps.length ? steps[s + 1] : lines.length
    const hasWhy = lines.slice(start, end).some((line) => WHY.test(line))
    if (!hasWhy) found.push({ line: steps[s] + 1 })
  }
  return found
}

export function run(base, head, deps) {
  if (!base) {
    deps.log('check-skill-why: no base sha, skipped')
    return 0
  }
  const files = skillPaths(deps.changed(base, head))
  let count = 0
  for (const file of files) {
    for (const item of stepWarnings(deps.read(file, head))) {
      count += 1
      deps.log(`::warning file=${file},line=${item.line}::Numbered step has no Why: line`)
      deps.log(`check-skill-why: ${file}:${item.line} numbered step has no Why: line`)
    }
  }
  deps.log(count === 0 ? 'check-skill-why: ok' : `check-skill-why: ${count} warning(s)`)
  return 0
}

function gitChanged(base, head) {
  const out = execFileSync('git', ['diff', '--name-only', '--diff-filter=ACMR', `${base}...${head}`], {
    encoding: 'utf8',
  })
  return out.split('\n').filter(Boolean)
}

function gitRead(file, head) {
  return execFileSync('git', ['show', `${head}:${file}`], { encoding: 'utf8' })
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const [base, head = 'HEAD'] = process.argv.slice(2)
  process.exit(run(base, head, { log: console.log, changed: gitChanged, read: gitRead }))
}
