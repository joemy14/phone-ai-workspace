# ARCHITECTURE.md — GitHub-First Phone Workflow

## High-Level Flow
- **Redmi 14C (Termux + GitHub App):** Edits docs/code, reviews PRs, approves merges/deploys.
- **GitHub Repository (Public):** Single source of truth for code, docs, branches, and PRs.
- **GitHub Actions (CI):** Runs automated checks and tests with unlimited free minutes on public repos.
- **GitHub Codespaces (On-demand):** Optional 2-core cloud Linux terminal when Termux hits Android limits.
- **AI Providers (Fallback Chain):** OpenRouter (`:free`) → Direct free APIs (Gemini / Groq) → Manual checkpoint.

## Security Boundary
- Secrets live ONLY in GitHub Repository Secrets or untracked local env files—never in tracked commits or frontend code.
