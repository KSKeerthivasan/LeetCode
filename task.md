# Execution Checklist (`task.md`)

## Phase 0: Repository & Hygiene Setup
- [ ] Initialize Git in `E:\ME\LeetCode` and connect remote `https://github.com/KSKeerthivasan/LeetCode.git`
- [ ] Create `.gitignore` (ignore `.env`, `.sync_checkpoint.json`, `__pycache__/`, `.pytest_cache/`)
- [ ] Create `.env.example` and local `.env` (gitignored) with `LEETCODE_SESSION` & `WINDOW_START=2026-07-24T00:00:00+05:30`
- [ ] Create `requirements.txt` (`requests`, `python-dotenv`, `pytest`)

## Phase 1A: Python Backfill & Index Engine
- [ ] Implement `scripts/common.py`:
  - [ ] Code normalizer (`\r\n` → `\n`, strip trailing whitespace) & SHA-256 helper
  - [ ] Difficulty mapper (`Easy` → `easy`, `Medium` → `med`, `Hard` → `hard`)
  - [ ] Zero-padded folder formatter (`0001-two-sum`)
  - [ ] Canonical per-problem `README.md` renderer & metadata parser
- [ ] Implement `scripts/sync.py`:
  - [ ] Auto-fetch `csrftoken` from `leetcode.com` if not provided
  - [ ] Paginate `/api/submissions/` with `1.5s–2.5s` delay + exponential backoff on `429`/`5xx`
  - [ ] Filter `Accepted` + `java` + `timestamp >= 2026-07-24 00:00:00 IST`
  - [ ] Fetch problem `topicTags` & `questionFrontendId` via `/graphql` (with cache & fallback for locked problems)
  - [ ] Process oldest → newest, skip identical hashes, overwrite & commit on optimized changes
  - [ ] Support `--dry-run` and checkpoint resume (`.sync_checkpoint.json`)
- [ ] Implement `scripts/build_index.py`:
  - [ ] Scan `easy/`, `med/`, `hard/` in numeric order
  - [ ] Generate `index.json` (with `topicTags` for future label filtering)
  - [ ] Generate root `README.md` with counts, tag summary, and problem table
- [ ] Write & run unit tests (`tests/test_sync.py`) covering all edge cases
- [ ] Run `python scripts/sync.py --dry-run` to verify exact problem count & dates
- [ ] Run `python scripts/sync.py` + `python scripts/build_index.py` and push initial commit to `main`

## Phase 1B: GitHub Actions Automation
- [ ] Create `.github/workflows/sync.yml`:
  - [ ] Trigger on `schedule` (every 12h), `workflow_dispatch`, and `push` to `main` (paths: `easy/**`, `med/**`, `hard/**`)
  - [ ] On `schedule`/`workflow_dispatch`: run `scripts/sync.py` with `LEETCODE_SESSION` secret
  - [ ] On `401`/`403` cookie expiry: abort cleanly & open 1 deduped GitHub Issue alert
  - [ ] Run `scripts/build_index.py` and commit/push with `[skip ci]` if changed
- [ ] Guide user to add `LEETCODE_SESSION` to GitHub Repository Secrets

## Phase 2: Chrome/Edge Browser Extension (Cookie-Expiry Proof)
- [ ] Create `extension/manifest.json` (Manifest V3, permissions: `storage`, `https://leetcode.com/*`, `https://api.github.com/*`)
- [ ] Create `extension/content.js` to capture `Accepted` Java submission details & code on `leetcode.com`
- [ ] Create `extension/background.js` with:
  - [ ] Identical code normalizer & SHA-256 check
  - [ ] Identical per-problem `README.md` template
  - [ ] GitHub Contents API `GET`/`PUT` with `409 Conflict` retry
- [ ] Create `extension/popup.html` & `extension/popup.js` for configuring PAT & repo (`KSKeerthivasan/LeetCode`)
- [ ] Verify end-to-end by loading unpacked extension and testing on a submission
