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

#### 2. `docs/research/phase3.md` (new file)
```markdown
# Phase 3 Research & Evaluation

**Constraints:** $0 budget, Redmi 14C phone-only workflow, single-agent sequential, pure-Markdown patterns only, no blind `-y` installs, no background servers or Docker.

| Item | Classification | Key findings | Source link | Date checked |
|---|---|---|---|---|
| `rohitg00/agentmemory` | Defer (tool) / Pattern (file-based memory notes) | Needs Node 20+, local daemon on ports 3111/3113, and optional model download. Does not fit a phone with no always-on server. | https://github.com/rohitg00/agentmemory | unverified |
| `volcengine/OpenViking` | Pattern (L0/L1/L2 summary layout) / Defer (runtime) | Layered context summary layout worth borrowing as a doc convention; full runtime deferred. | https://github.com/volcengine/OpenViking | unverified |
| `browser-use/browser-use` | Defer | Needs Python 3.11+ and a browser runtime. Too heavy for phone-only use. | https://github.com/browser-use/browser-use | unverified |
| `cathrynlavery/diagram-design` | Unverified candidate | Candidate for HTML/SVG diagrams. Pin nothing in this PR. | https://github.com/cathrynlavery/diagram-design | unverified |
| `briiirussell/cybersecurity-skills` | Unverified candidate | Only `secrets-audit`, `agent-supply-chain-audit`, and `owasp-audit` would ever be reviewed, in a separate PR. Pin nothing here. | https://github.com/briiirussell/cybersecurity-skills | unverified |
| `walkinglabs/awesome-harness-engineering` | Pattern / reference index | Reference index for harness primitives only; not an installed package. | https://github.com/walkinglabs/awesome-harness-engineering | unverified |
| Scientific agent skills | Unverified: defer | No repo pinned; defer until a concrete coursework or data task requires it. | unverified | unverified |
| `find-skills` (vercel-labs) | Pattern (vetting rules only) | Real `SKILL.md` in the open skills ecosystem (`npx skills find [query]`, `npx skills add`). Adopt vetting rules only: check source reputation, stars (>=100), installs, read `SKILL.md` before use, no `-y` installs. | https://github.com/vercel-labs/skills | unverified |
| `Agent Reach` | Unverified | Skip until existence, source repo, and free/local requirements are verified directly. | unverified | unverified |

## Security Note
Public reports have found risky instructions in a share of published agent skills. Every skill must be read and audited in a separate review PR before pinning.