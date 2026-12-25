# LOOPS.md — Bounded Agent Loop Spec

## Purpose
Define a bounded, single-agent sequential loop that executes one scoped task at a time, verifies its own output, self-corrects, and stops cleanly at a `CHECKPOINT:`.

## Phone-Only Stack
Google Antigravity Mobile (Remote Agents) for cloud edits and PRs; GitHub Mobile for review and approvals; GitHub Actions (`Workspace CI`) for automated tests; free Claude/ChatGPT apps for manual planning and handoffs. Termux is optional and no workflow depends on it.

## Initializer vs. Worker
- **Initializer (one pass):** Read `AGENTS.md`, `SKILLS.md`, the PR template, and the current checkpoint; define scope on a `feat/<name>` branch; write acceptance criteria before editing.
- **Worker (bounded loop):** Execute one scoped step; never merge to `main`.

## Loop Spec
| Field | Rule |
|---|---|
| Trigger | Manual `workflow_dispatch` from the owner, or a scoped issue |
| Scope | One feature or fix per branch |
| Verification | Real checks (`python3 -m unittest discover -s tests -v`, docs/secret checks, `Workspace CI`) with captured output |
| Self-correction | On failure: read the exact error, apply the smallest fix, re-verify. Record recurring mistakes as rules in `AGENTS.md`. |
| Max turns | **5 per run** (hard cap) |
| Escalation | After 5 turns, any `429`/`402`, empty reply, or blocked approval: stop and write a `CHECKPOINT:` |

## Checkpoint Format (`docs/checkpoints/<name>.md`)
```text
CHECKPOINT: <branch-name>
Date: YYYY-MM-DD
Status: paused | blocked | ready-for-review
Turns Used: N / 5
Last AI: <provider/model>
Completed:
- <step, with real command output or PR link>
Blocker / Next Step:
- <exact next action>
