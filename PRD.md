# PRD.md — Phone-First AI Development Workspace

## Goal
Build a lightweight, free-first software development workflow usable entirely from an Android phone (Redmi 14C).

## MVP Scope (Phase 1)
1. Public GitHub repository with core documentation (`AGENTS.md`, `SKILLS.md`, `PROMPT.md`, `PRD.md`, `ARCHITECTURE.md`, `ROADMAP.md`, `PROVIDER_MATRIX.md`, `DECISIONS.md`).
2. `.gitignore` blocking secrets and local scratch files.
3. Automated GitHub Actions CI workflow that checks required files and scans for accidental secret leaks.
4. Clear role-based workflow with free-tier AI fallback rules.

## Out of Scope for MVP
- Native Android app
- Local Docker stacks or heavy local LLMs on the phone
- Parallel multi-agent swarms
- Experimental languages/tools requiring heavy infrastructure (e.g., Rattle, cmux)
