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
```

## Reusable Loop Templates (Single-Agent, Quota-Safe)

### Template A: Fix CI Until Green (PR Babysitter)
- **Trigger:** Failing check on an open `feat/<name>` PR.
- **Scope:** Minimal fix for the failing check only (no unrelated refactors).
- **Verification:** Re-run the failing test locally (`python3 -m unittest discover -s tests -v` or `node --test tests/test_api_github.mjs`) and confirm `Workspace CI` passes after push.
- **Self-correction:** Read the exact failure log, fix root cause, re-verify.
- **Max turns:** **3 repair iterations** (or **2 consecutive identical failures**).
- **Escalation:** Stop and write a `CHECKPOINT:` with the last exit code and failing log snippet.

### Template B: De-Sloppify Pre-PR Pass
- **Trigger:** Feature work complete on `feat/<name>`, before opening a PR.
- **Scope:** Diff-only review (`git diff origin/main...HEAD`).
- **Verification:** Remove debug prints, dead code, unused imports, and unrequested edits; re-run tests if any code line changed.
- **Max turns:** **2 passes**.
- **Escalation:** If cleanup surfaces a broader bug, stop and log it in a `CHECKPOINT:` or follow-up issue rather than expanding the PR.

### Template C: Compounding Graph (Rule → Guard)
- **Trigger:** Same mistake appears twice across runs.
- **Scope:** One small rule update in `AGENTS.md` + one automated check in `.github/workflows/ci.yml` or `tests/`.
- **Verification:** Confirm the new check fails on the bad pattern and passes on `main`.
- **Max turns:** **2 passes**.
- **Escalation:** Stop and open a draft PR for owner review.

## Harness Guardrails (Policy-Only, No Local Daemons)
- **`runaway-guard` pattern:** Hard cap of 5 turns per run (3 for CI repair), stop after 2 consecutive identical failures, never retry infinitely on HTTP `429`/`402`.
- **`claim-check` pattern:** Never claim tests pass or CI is green without fresh command output in the same turn/PR.
- **`rules-to-guards` pattern:** Promote repeated `AGENTS.md` mistakes into automated `Workspace CI` or unit-test checks.
- **`loop-design-check` & `verification-loop` (from `affaan-m/ECC`):** Define a machine-decidable exit condition, boundary rules, and retry cap before starting a loop.

