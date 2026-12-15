// Behaviour of check-skill-why: a numbered step in SKILL.md needs a Why: line.
// The check prints a warning and exits 0.

import { test } from 'node:test'
import assert from 'node:assert/strict'
import { run, skillPaths, stepWarnings } from './check-skill-why.mjs'

test('a numbered step with no Why line is a warning', () => {
  const found = stepWarnings('1. Run the checker.\n2. Read the card.\n   Why: The card is the record.\n')
  assert.deepEqual(found.map((item) => item.line), [1])
})

test('a Why line under the step clears the warning', () => {
  const text = '1. Run the checker.\n   Why: The checker is the record.\n'
  assert.deepEqual(stepWarnings(text), [])
})

test('a numbered list inside a code fence is not a step', () => {
  const text = '```\n1. Not a step.\n```\n1. Run the checker.\n   Why: The checker is the record.\n'
  assert.deepEqual(stepWarnings(text), [])
})

test('a tilde fence is not a step', () => {
  const text = '~~~\n1. Not a step.\n~~~\n1. Run the checker.\n'
  assert.deepEqual(stepWarnings(text).map((item) => item.line), [4])
})

test('only SKILL.md paths are checked', () => {
  assert.deepEqual(
    skillPaths(['README.md', 'skills/example/SKILL.md', 'SKILL.md', 'skills/example/notes.md']),
    ['skills/example/SKILL.md', 'SKILL.md'],
  )
})

test('no base sha skips the check and exits 0', () => {
  const logs = []
  const code = run('', 'HEAD', {
    log: (line) => logs.push(line),
    changed: () => {
      throw new Error('git must not run')
    },
    read: () => {
      throw new Error('git must not run')
    },
  })
  assert.equal(code, 0)
  assert.match(logs.join('\n'), /no base sha, skipped/)
})

test('warnings still exit 0', () => {
  const logs = []
  const code = run('base', 'head', {
    log: (line) => logs.push(line),
    changed: () => ['skills/example/SKILL.md', 'README.md'],
    read: () => '1. Run the checker.\n',
  })
  assert.equal(code, 0)
  assert.match(logs.join('\n'), /skills\/example\/SKILL\.md:1/)
  assert.match(logs.join('\n'), /1 warning/)
})

test('a clean skill logs ok and exits 0', () => {
  const logs = []
  const code = run('base', 'head', {
    log: (line) => logs.push(line),
    changed: () => ['skills/example/SKILL.md'],
    read: () => '1. Run the checker.\n   Why: The checker is the record.\n',
  })
  assert.equal(code, 0)
  assert.match(logs.join('\n'), /check-skill-why: ok/)
})
