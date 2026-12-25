# SKILLS.md — Portable Prompt & Workflow Conventions

> These are reusable prompt instructions, NOT built-in IDE slash commands.

- `/prompt-master` — Rewrite a rough idea into a clear, scoped engineering prompt with constraints and acceptance criteria.
- `/grill-me` — Ask one high-impact clarifying question at a time before designing or coding.
- `/how-to` — Give step-by-step instructions verified for Android / Termux / GitHub mobile.
- `/write-a-skill` — Turn a repeated workflow into a short reusable checklist or prompt block.
- `/handoff` — Summarize current branch, completed steps, exact blockers, and next step so another AI can resume cleanly.
- `/council` — Compare recommendations from 2+ free models before committing to an architecture choice.
- `/improve` — Audit an existing plan, file, or diff for bugs, bloat, or unnecessary dependencies.

## Installed Agent Skills (`.agents/skills/`)

Audited via the `find-skills` methodology (pure Markdown `SKILL.md` files, zero executable scripts, no `-y` blind installs).

| Category | Skill | Upstream (Pinned SHA) | License | `skills.sh` Installs | Workspace Note |
| :--- | :--- | :--- | :--- | :--- | :--- |
| PR Review | [requesting-code-review](.agents/skills/requesting-code-review/SKILL.md) | `obra/superpowers@522986d` | MIT | 321.7K | Run [code-reviewer.md](.agents/skills/requesting-code-review/code-reviewer.md) **inline in one sequential pass** (no subagent dispatch under our single-agent rule). |
| Testing / Verification | [verification-before-completion](.agents/skills/verification-before-completion/SKILL.md) | `obra/superpowers@522986d` | MIT | 327.7K | Enforces fresh command output before any pass/complete claim. *(Defer `anthropics/skills@webapp-testing` until Phase 3 Playwright.)* |
| Docs / Changelog | [changelog-generator](.agents/skills/changelog-generator/SKILL.md) | `ComposioHQ/awesome-claude-skills@be2a406` | Apache-2.0 (README badge; no root `LICENSE` file) | Unverified in search | Pure Markdown changelog workflow from git history. |

