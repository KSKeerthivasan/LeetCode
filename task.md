# Execution Checklist (`task.md`)

## Phase 0: Repository & Hygiene Setup
- [x] Initialize Git in `E:\ME\LeetCode` and connect remote `https://github.com/KSKeerthivasan/LeetCode.git`
- [x] Create `.gitignore` (ignore `.env`, `.sync_checkpoint.json`, `__pycache__/`, `.pytest_cache/`)
- [x] Create `.env.example` and local `.env` (gitignored) with `LEETCODE_SESSION` & `WINDOW_START=2026-07-24T00:00:00+05:30`
- [x] Create `requirements.txt` (`requests`, `python-dotenv`, `pytest`)

## Phase 1A: Python Backfill & Index Engine
- [x] Implement `scripts/common.py` (normalizer, SHA-256, difficulty mapper, zero-padding, canonical README template)
- [x] Implement `scripts/sync.py` (GraphQL `submissionList` + `submissionDetails`, backoff, `401`/`403` AuthError, chronological commits)
- [x] Implement `scripts/build_index.py` (scans `easy/`, `med/`, `hard/` -> root `README.md` + `index.json`)
- [x] Write & run unit tests (`tests/test_sync.py` — 5/5 passing)
- [x] Run `python scripts/sync.py --dry-run` (45 Accepted Java submissions across 20 problems)
- [x] Run `python scripts/sync.py --commit-each` + `python scripts/build_index.py`

## Phase 1B: GitHub Actions Automation
- [x] Create `.github/workflows/sync.yml` (12h cron, `push` index rebuild, cookie-expiry issue alerter)
- [ ] User action: Add `LEETCODE_SESSION` to GitHub Repository Secrets (for scheduled sync)

## Phase 2: Chrome/Edge Browser Extension (Cookie-Expiry Proof)
- [x] Create `extension/manifest.json`, `page_hook.js`, `content.js`, `background.js`, `popup.html`, `popup.js`
- [ ] User action: Load `E:\ME\LeetCode\extension` unpacked in Chrome/Edge and save PAT in popup
