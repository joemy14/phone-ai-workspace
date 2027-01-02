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

## ADR-004: Phase 2 Tooling Evaluation (Defer / Exclude / Adopt)
- **Decision:**
  - **Optional / defer from repo root:** `INK-Q/agy-fast` (MIT, Node `>=20`, zero runtime deps, supports `--project` install into `<repo>/.agents/plugins/agy-fast`). Deferred because it is a local stdio MCP server + `SessionStart` hook (not hosted cloud MCP for Antigravity Mobile Remote Agents), adds `~11.5 KB` (~3k tokens) always-on context overhead, and `apply_edits` bypasses native per-step inline diff cards (hurting phone diff review unless restricted to read-only `--tools`).
  - **Adopt methodology only:** `vercel-labs/skills` (`find-skills`) safety criteria — verify source reputation, stars (`>=100`), installs (`1K+`), inspect `SKILL.md`, and **never** use `-y` blind installs.
  - **Defer:** `1jehuang/jcode` (Rust harness optimized for heavy parallel multi-agent workflows; conflicts with Redmi 14C limits and serialized single-agent quota rule).
  - **Defer:** `google-research/harness2` (recursive `Propose–Probe–Compose` harnessing framework; multiplies LLM calls/quota beyond free-tier MVP needs).
  - **Exclude (do not install):** `SnailSploit/Claude-Red` (offensive security / red-team `SKILL.md` library — SQLi, shellcode, EDR evasion, exploit dev; out of scope for this public general-purpose dev workspace).
- **Workflow rule:** Single-agent `branch -> CI verify -> PR with real output -> human approval` (no swarms, no direct pushes/merges to `main`).

## ADR-006 — Remove Termux as a Required Tool; Defer T3 Code and CLI Account Pooling

- **Date:** 2026-12-26
- **Status:** Accepted
- **Context:** Termux added too much maintenance overhead on the Redmi 14C. Google Antigravity Remote and GitHub Actions already cover cloud execution and automated testing.
- **Decision:** Remove Termux as a required tool. Our supported stack is Antigravity Mobile, GitHub Mobile, GitHub Actions CI, and the free Claude/ChatGPT apps for manual planning and handoffs.
- **Deferred:**
  - **T3 Code (`pingdotgg/t3code`):** requires a host computer running local agent CLIs, so it doesn't fit a phone-only setup.
  - **CLI account pooling (Claude Code / Codex):** Claude Code has no free tier, and Codex CLI/heavy workflows require paid plans.
- **Consequences:** No local shell required on the phone. All automated checks run in `Workspace CI` or Antigravity Remote.

## ADR-007: Phase 3 Bounded Loops & Selective Harness Patterns
- **Date:** 2027-01-02
- **Status:** Accepted (pending PR review)
- **Context:** Boris Cherny's loop/graph approach shifts work from one-off prompting to bounded, self-verifying loops that compound mistakes into durable rules. Full external catalogs (`affaan-m/ECC`) and local transcript-hook daemons (`RyanAlberts/best-of-Agent-Harnesses`) add heavy overhead unsuitable for a phone-only, free-tier setup.
- **Decision:**
  - **Adopt Markdown patterns only** in `LOOPS.md`:
    - From `affaan-m/ECC`: `loop-design-check` (machine-decidable exit criteria + retry cap) and `verification-loop` (build/test/security/diff gates).
    - From `cobusgreyling/loop-engineering` & `serenakeyitan/awesome-agent-loops`: Template A (`Fix CI Until Green / PR Babysitter`, max 3 turns) and Template B (`De-Sloppify` pre-PR pass, max 2 turns).
    - From `RyanAlberts/best-of-Agent-Harnesses`: policy equivalents of `runaway-guard`, `claim-check`, and `rules-to-guards` (Template C).
  - **Do not import** ECC's full agent/skill catalog or install local hook/CLI daemons.
  - **Separate PR:** Keep the `actions/checkout@v4` Node 20 deprecation bump in its own small PR after this one.
- **Note on ADR numbering:** Uses `ADR-007` to avoid conflicting with existing `ADR-006` on `main`.
