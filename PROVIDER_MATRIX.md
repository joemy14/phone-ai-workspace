# PROVIDER_MATRIX.md — Free AI Routing & Fallback

> Last verified: 2026-12-24
> Free-tier models, rate limits, and availability change frequently. Re-verify before changing defaults.

## Fallback Order (On HTTP 429 / Quota Exhausted / Outage)
1. **Primary Router — OpenRouter (`:free` models)**
   - Use for: General planning, code generation, and PR review.
   - Caveat: Strict rate limits and rotating free model IDs; account privacy/data settings may block some free routes.
2. **Secondary Backup — Direct Free APIs (e.g., Google AI Studio / Groq free tier)**
   - Use when: OpenRouter returns `429` or `402`.
   - Caveat: Keep separate env var names in GitHub Secrets (`OPENROUTER_API_KEY`, `GEMINI_API_KEY`, `GROQ_API_KEY`).
3. **Manual Checkpoint (Zero-Quota Mode)**
   - If all free APIs are rate-limited: commit current work to the `feat/` branch, log the exact next step in a GitHub Issue or draft PR, and pause until limits reset.

## Role-to-Provider Assignment
| Role | Preferred Tier | Behavior on Rate Limit |
| :--- | :--- | :--- |
| **Planner** | High-reasoning free model | Fall back to secondary free API |
| **Builder** | Fast coding-focused free model | Retry once, then switch provider |
| **Reviewer** | Strict/analytical free model | Switch provider; never skip security check |
| **Tester** | GitHub Actions (non-LLM) | Runs automatically with zero AI quota |
| **Release Assistant** | Lightweight fast free model | Draft locally / template PR summary |
