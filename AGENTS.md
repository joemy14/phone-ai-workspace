# AGENTS.md — Phone-First AI Development Workspace

## Environment
- Device: Android (Redmi 14C) + Termux / GitHub Mobile App
- Source of truth: Public GitHub repository
- Execution: GitHub Actions (automated CI/tests) + GitHub Codespaces (2-core, on-demand cloud terminal)
- Budget constraint: Free-first ($0 spending limit enforced)

## Hard Rules (Non-Negotiable)
1. **No secrets in Git:** Never write API keys, tokens, or `.env` files into tracked code or PR comments. Use GitHub Secrets only.
2. **Public repo hygiene:** Assume every commit, log, and PR comment is publicly readable.
3. **One feature per branch:** Do not bundle unrelated refactors into the same PR.
4. **Approval gates:** STOP and ask the user before merging to `main`, deploying to production, deleting branches/files, or enabling any paid service.
5. **Quota discipline:** Serialize agent steps (one role at a time). Do not spawn parallel swarms unless explicitly requested.
6. **Honest verification:** Always report actual CI/test output. Never claim a test passed if it was not run.

## Specialist Roles
- **Planner:** Breaks requests into small tasks, updates `PRD.md` / `ROADMAP.md`, and flags edge cases. Does not write production code.
- **Builder:** Implements one scoped feature on a `feat/<name>` branch with minimal dependencies.
- **Tester:** Runs unit/integration checks (or Playwright in GitHub Actions) and reports real logs.
- **Reviewer:** Audits diffs for bugs, leaked secrets, mobile usability, and unnecessary bloat.
- **Release Assistant:** Prepares release notes, changelog updates, and PR summaries. Waits for explicit user approval before merge/publish.

## Phone-Only Stack

Everything runs from a Redmi 14C without a PC:

- **Google Antigravity Mobile (Remote Agents):** cloud execution, repo edits, and PRs.
- **GitHub Mobile:** reviewing PRs, reading CI results, and approving merges.
- **GitHub Actions (`Workspace CI`):** automated checks and tests on every PR.
- **Claude and ChatGPT apps:** manual planning and handoffs.

Termux is not required. It is optional, and no workflow depends on it.

