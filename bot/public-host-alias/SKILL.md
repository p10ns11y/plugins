---
name: public-host-alias
description: >-
  use this before writing or reviewing any git commit, PR, issue, comment, or
  public doc that mentions a machine, host, laptop, path, username, Tailscale,
  or VNC — replace real host names with stable aliases
---
# Public host alias

Real laptop hostnames, OS usernames, home paths, Tailscale/CGNAT IPs, and VNC/local logins must not appear on any public surface. This is OPSEC / information disclosure, not a remote exploit. Treat a miss as a hard fail, same class as leaking employer names or vault paths.

## Surfaces

**Public (hard deny):** GitHub and public Origin — repo files, PR title/body, issue title/body, commit messages, comments, websites, READMEs, eval notes, dashboards.

**Private (real names OK):** operator chat, private local notes and private files on the agent's own computer that are not committed.

## Aliases

Use the project's documented aliases. Default map when none is documented:

- first Linux laptop → `laptop-1`
- second laptop → `laptop-2`
- Mac mini → `mac-mini`
- the owner's bot computer → `my computer` in user-facing prose (never an internal nickname)

Never invent a new public nickname for a real host.

## Preflight (every commit / PR / issue)

1. Search the diff **and** the PR/issue title and body for real hostnames, usernames, home-directory paths, Tailscale CGNAT IPs, and VNC logins.
2. If any hit: rewrite to an alias. Do not open or push until the search is clean.
3. Do not write `@someone rebuild on <real-host>` in a PR. Write `@someone rebuild on laptop-1`.

## Already leaked

Rewrite to aliases in a quiet follow-up. Do not open a public post-mortem that repeats the real name. Do not force-push history unless the operator asks.

## Not a security incident

A unique hostname in a public PR does not grant access. It fingerprints a home machine and helps correlate other leaks. Fix the copy; do not wipe the machine or rotate credentials for the name alone.
