# AGENTS.md — Project Guidelines for AI Coding Agents

## Project Overview
Automated LeetCode-to-GitHub Java solution archival and sync system for `https://github.com/KSKeerthivasan/LeetCode.git`.
- **Phase 1A:** Local Python backfill script (`scripts/sync.py`) for filtered historical Java submissions (`2026-07-24` IST → present).
- **Phase 1B:** GitHub Actions scheduled sync + master index builder (`scripts/build_index.py`) + cookie-expiry issue alerter.
- **Phase 2:** Unpacked Chrome/Edge browser extension (`extension/`) for instant, cookie-expiry-proof sync on Accepted Java submissions.

## Hard Rules (Non-Negotiable)
1. **Never commit secrets.** `LEETCODE_SESSION`, `csrftoken`, and GitHub PATs must NEVER appear in committed files, logs, or tests. Local secrets live only in `.env` (gitignored). CI secrets live in GitHub Actions Secrets.
2. **Spec-first discipline.** Do not implement features outside `spec.md` without updating `spec.md` first.
3. **Single Source of Truth for `README.md`:**
   - Per-problem `README.md` must use the exact shared template defined in `spec.md` across both `scripts/sync.py` and `extension/`.
   - Root `README.md` and `index.json` are generated **only** by `scripts/build_index.py`. Never edit them manually or from the browser extension.
4. **Directory & Naming Convention:**
   - Difficulty folders: `easy/`, `med/`, `hard/` (strictly lowercase; LeetCode `"Medium"` maps to `med/`).
   - Problem folders: `<zero-padded-4-digit-id>-<title-slug>/` (e.g., `0001-two-sum/`).
   - Files inside each problem folder: `Solution.java` and `README.md`.
5. **Smart Deduplication:**
   - Normalize line endings (`\r\n` → `\n`) and strip trailing whitespace per line before computing SHA-256.
   - Skip commits if the normalized hash matches the existing `Solution.java`.
   - Overwrite `Solution.java` if the hash differs (optimized re-submissions); Git history preserves older versions.
6. **Zero-Cost Constraint:** All tooling, workflows, and APIs used must remain \$0/month.

## Commands
- Run unit tests: `python -m pytest tests/ -v`
- Run dry-run backfill locally: `python scripts/sync.py --dry-run`
- Run full backfill/sync locally: `python scripts/sync.py`
- Rebuild master index: `python scripts/build_index.py`
