# DECISIONS.md — Architecture Decision Log

## ADR-001: GitHub-First Instead of Native Android App
- **Decision:** Use a public GitHub repo + Termux + GitHub Actions/Codespaces instead of building a custom Android app.
- **Why:** Zero mobile build overhead, free unlimited CI on public repos, and works smoothly on a Redmi 14C.

## ADR-002: Public Repository
- **Decision:** Keep the workspace repo public.
- **Why:** Unlocks unlimited free GitHub Actions minutes; requires strict secret hygiene.

## ADR-003: Exclude cmux and Anthropic Rattle from MVP
- **Decision:** Do not include `cmux` or `Rattle` in the core stack.
- **Why:** `cmux` targets macOS; `Rattle` is an early research preview with heavy requirements unsuitable for a lightweight free MVP.
