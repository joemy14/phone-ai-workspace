## Summary
<!-- 1–3 concise bullet points describing what changed and why. -->
- 

## Linked Phase / Issue
<!-- e.g. Phase 2, Closes #2 -->
- 

## Verification (Actual Command Output Required)
<!-- Paste the real command run and its exit/pass summary. Do NOT claim a check passed if it was not run. -->
```text
Command:
Result:
```

## Single-Agent & Public-Repo Hygiene Checklist
- [ ] **Branch-only change:** Targets `main` from a scoped `feat/<name>` branch (no unrelated refactors)
- [ ] **Single-agent discipline:** Executed sequentially (no parallel swarms)
- [ ] **No secrets leaked:** No API keys, tokens, or real `.env` files in diff, logs, or PR text
- [ ] **Public-repo safe:** Safe for anyone to read publicly
- [ ] **Docs updated:** Updated `DECISIONS.md` / `SKILLS.md` / `ROADMAP.md` if behavior or tooling changed

## Human Approval Gate
- [ ] **Owner approval:** Explicitly reviewed and approved by repo owner before merging to `main`
