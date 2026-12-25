# PHASE2_BOARD.md — Project Board PWA (Spec)

**Status:** Spec only. No code yet.
**Repo visibility:** Public. Everything shown or stored here is visible to anyone.

## Goal
A phone-first web app (PWA) that shows the status of the owner's connected GitHub repos and generates ready-to-paste prompts for Claude, Gemini, and ChatGPT.

## Non-goals (phase 2)
- No zip import or file upload.
- No writes to GitHub (no commits, no branches, no PRs created by the app).
- No AI API calls.
- No GitHub OAuth (single-owner app; OAuth is a later ADR).
- No database. Data comes from GitHub on each load.
- No running any project code.

## Users
One owner, on a Redmi 14C, in Chrome or an installed PWA.

## Screens

### S1. Project list
- One card per connected repo: name, default branch, open issue count, open PR count, latest `Workspace CI` status on `main`.
- Tap a card to open S2.
- Empty state: "No repos connected. Add repo names in `config/projects.json`."

### S2. Progress view (per repo)
- Open PRs: title, branch, updated time, CI status (pass / fail / pending / none).
- Open issues: title, labels, updated time.
- Recent merged PRs: last 5.
- Latest `docs/checkpoints/*.md` status line (Status, Turns Used), if the file exists.
- Each item links to GitHub. No inline actions.

### S3. Prompt builder
- Pick an AI: Claude, Gemini, or ChatGPT.
- Pick a purpose: Plan, Build, Review, Handoff.
- Output: one copy-ready prompt, plus a "Copy" button.
- The prompt is assembled from:
  1. The repo's `PROMPT.md` (first 4,000 characters).
  2. The latest checkpoint file (full text).
  3. Titles of open PRs and open issues (max 10 each).
  4. A fixed role preamble per AI and purpose (stored in `config/prompt-templates/`).
- Before output, the builder scans the assembled text for secret-like strings (see Security) and refuses to output if any match.
- Each prompt ends with: "Do one step. Report real command output. Do not claim tests passed without output."

## Data sources (GitHub REST API, read-only)
- `GET /repos/{owner}/{repo}`
- `GET /repos/{owner}/{repo}/pulls?state=open` and `state=closed` (recent 5 merged)
- `GET /repos/{owner}/{repo}/issues?state=open` (filter out PRs)
- `GET /repos/{owner}/{repo}/commits/{ref}/check-runs` for CI status
- `GET /repos/{owner}/{repo}/contents/{path}` for `PROMPT.md` and checkpoints
- Responses are cached in memory for 5 minutes. Respect GitHub rate limits and show a message on 403 or 429.

## Architecture
- **Frontend:** static PWA (HTML, CSS, vanilla JS or a single small framework). Installable via a web manifest and a service worker that caches the app shell only, never API responses.
- **Backend:** one serverless function on Vercel (`/api/github`) that proxies read-only GitHub calls. It holds the token.
- **Config:** `config/projects.json` lists `owner/repo` names. No secrets in this file.
- **Token:** one fine-grained GitHub personal access token, read-only (Contents, Pull requests, Issues, Checks, Metadata), limited to the connected repos. Stored only as a Vercel environment variable named `GITHUB_READ_TOKEN`.

## Security rules
1. The token never reaches the browser. The browser calls only `/api/github`.
2. The function accepts only allowlisted repos from `config/projects.json`. Any other repo returns 404.
3. The function accepts only the GET endpoints listed above. Anything else returns 405.
4. Secret scan on prompt output: refuse if text matches common key patterns (for example `ghp_`, `github_pat_`, `AKIA`, `sk-`, `AIza`, and long hex or base64 strings adjacent to words like `key`, `token`, or `secret`).
5. No logging of request bodies or tokens. Errors show a short message only.
6. Verify the token's scopes are read-only before enabling the function.

## Free-tier checks (must verify before deploy)
- Vercel Hobby plan: confirm current limits and that personal, non-commercial use is allowed. Record the check date and URL in `docs/research/providers.md`.
- GitHub Actions on public repos: confirm current terms for unlimited minutes. ADR-002 depends on this.
- GitHub API rate limits for authenticated requests. Record the current limit.

## Acceptance criteria
- AC1: Installs to the home screen on Android Chrome; opens offline to the app shell with a clear "no connection" message for data.
- AC2: S1 shows correct counts for at least two connected repos (verified against the GitHub web UI, with a screenshot in the PR).
- AC3: S2 shows open PRs with CI status; a failing PR shows "fail".
- AC4: S3 output for each of the 3 AIs × 4 purposes contains the checkpoint text and PR titles.
- AC5: A test fixture containing a fake `ghp_` string makes the builder refuse output.
- AC6: The function returns 405 for a POST and 404 for a repo not in the allowlist (tests required).
- AC7: No token appears in the built client bundle (grep check in CI).
- AC8: `Workspace CI` is green on every PR.

## Build order (one PR per step)
1. `feat/board-api` — `/api/github` function, allowlist, method checks, tests (AC6, AC7).
2. `feat/board-list` — S1 with mocked data tests.
3. `feat/board-progress` — S2 with mocked data tests.
4. `feat/board-prompts` — S3, template files, secret scanner, tests (AC4, AC5).
5. `feat/board-pwa` — manifest, service worker, install check (AC1).
6. `feat/board-deploy` — Vercel project setup, environment variable, deploy checklist. Owner approves the deploy.

## Approval gates
- Owner approves this spec before any build PR is opened.
- Owner approves the Vercel deploy and the creation of the read-only token.
- Owner merges every PR.

## Open questions
1. Which repos go in `config/projects.json` first? (Default: `joemy14/phone-ai-workspace` only.)
2. Is a personal Vercel account acceptable for hosting? (Default: yes, after the free-tier check.)