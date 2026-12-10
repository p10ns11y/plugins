---
name: pulse-ownership
description: >-
  use this before admitting, verifying, citing, or writing any pulse, Channel
  IR, hiring ledger, or memory store — read the master ownership map first and
  do not treat replicas as SoT
---
# Pulse ownership

There is one living ownership map. Dated scatter snapshots are not SoT.

## Before you write

1. Read the project's master map (the coordinator bot keeps it at `ops/ensembly-pulse/OWNERSHIP.md` when that path exists).
2. Classify the store: SoT, aux, replica, or archive.
3. Write only if you are the listed writer. If you are not, cite or stop.

## Hard law

- Kernel owns graph G and Channel IR. Pulse informs. Pulse never writes G.
- Hiring Wait/Done/reject: hiring ledger + Ensembly. Do not invent rows.
- Replicas (week37 JSON copies, menubar IR, smoke packs, grocery fixtures) are never SoT.
- laptop-1 imports packs. It is not a second ops writer.
- Public git uses laptop-1 / laptop-2 / mac-mini only.

## After an ownership change

Update the master map in the same turn. Do not leave the change only in chat or in a dated snapshot.
