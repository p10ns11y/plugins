# Handover

Every agent-to-agent handover (house desk → house desk, orchestrator → worker) states a **contract** (what must come back) and a **hop** (who runs next).

| Field | Value |
|-------|--------|
| **from** | caller |
| **to** | callee |
| **contract** | tests: `<cmd>` passing · sha: `<sha>` · smoke: `<result>` · evidence: `<link>` |
| **hop** | next: `<agent>` · on fail: `<agent>` |

Fill `<…>` on return; a contract with an empty slot is not done.

When pstack is installed, the first line of a worker kickoff is `Read <path>/worker.md before anything else.`, with `<path>` the absolute path of the installed `poteto-mode` folder. Keep the rest of the kickoff to the goal and the task. House HITL still wins on secrets, prod, irreversible git, and unknown auth. Do not paste `worker.md` into this plugin.

```mermaid
flowchart LR
  Caller -->|contract| Callee
  Callee -->|hop| Next
  Callee -->|fail| Resume
```
