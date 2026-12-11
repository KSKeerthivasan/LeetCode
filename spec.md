# Specification: LeetCode Java Auto-Sync & Archive

## 1. Title & Metadata
- **Project:** LeetCode Java Solutions Auto-Sync (`KSKeerthivasan/LeetCode`)
- **Date:** 2026-12-11
- **Status:** Approved for Implementation
- **Target Directory:** `E:\ME\LeetCode`
- **Remote Repository:** `https://github.com/KSKeerthivasan/LeetCode.git`

---

## 2. Context
The user has completed ~57 LeetCode problems, including older copy-paste completions that must be excluded. Only genuine **Java** `Accepted` submissions completed within the target window (**2026-07-24 00:00:00 IST** to present) should be archived into a clean, LeetCode-ordered GitHub repository, with ongoing automatic synchronization for all future Java solves—at **\$0/month** cost and resilient against LeetCode session cookie expiry.

---

## 3. Functional Requirements (RFC 2119)

### Filtering & Backfill
- **FR-1:** The sync engine **MUST** fetch historical submissions using LeetCode's authenticated paginated submissions API (`/api/submissions/?offset=<n>&limit=20`), NOT `recentAcSubmissionList` (which caps at 20 items).
- **FR-2:** The sync engine **MUST** filter submissions to include ONLY:
  - `status_display == "Accepted"`
  - `lang == "java"`
  - `timestamp >= WINDOW_START_UTC` (where `WINDOW_START` defaults to `2026-07-24T00:00:00+05:30`, i.e., `1784831400` UTC).
- **FR-3:** During backfill, filtered submissions **MUST** be processed chronologically from **oldest to newest** so Git commit history reflects the user's real optimization progression.

### Directory & File Structure
- **FR-4:** Top-level difficulty directories **MUST** be strictly named `easy/`, `med/`, and `hard/`. LeetCode `"Medium"` **MUST** map to `med/`.
- **FR-5:** Each problem **MUST** reside in `<difficulty>/<padded-id>-<title-slug>/` where `<padded-id>` is zero-padded to at least 4 digits (e.g., `easy/0001-two-sum/`).
- **FR-6:** Each problem folder **MUST** contain:
  - `Solution.java` — the accepted Java source code.
  - `README.md` — generated from the canonical template containing: Problem ID & Title, LeetCode URL, Difficulty, official **Topic Tags** (e.g., `Two Pointers`, `Sliding Window`), Runtime, Memory, and Submission Date (IST).

### Smart Deduplication & Optimization Updates
- **FR-7:** Before writing `Solution.java`, the system **MUST** normalize both the incoming code and any existing `Solution.java` (`\r\n` → `\n`, strip trailing whitespace per line, ensure single trailing newline) and compare their SHA-256 hashes.
- **FR-8:** If the hashes match, the system **MUST** skip the submission (no duplicate commit).
- **FR-9:** If the hashes differ, the system **MUST** overwrite `Solution.java` and update `README.md` with the new runtime/memory/date stats.

### Ongoing Auto-Sync & Cookie Expiry Resilience
- **FR-10:** Phase 1B (`.github/workflows/sync.yml`) **MUST** run on a cron schedule (every 12 hours) to pull new Java `Accepted` submissions.
- **FR-11:** On HTTP `401`/`403` or unauthenticated GraphQL response, Phase 1B **MUST** abort cleanly without modifying repo files and **MUST** open **at most one** open GitHub Issue (deduped by label/title) notifying the user to refresh `LEETCODE_SESSION`.
- **FR-12:** Phase 2 (`extension/`) **MUST** detect `Accepted` Java submissions in Chrome/Edge on `leetcode.com`, apply the exact same hash check and `README.md` template, and push directly to GitHub via the Contents API—continuing to sync even if GitHub Actions' `LEETCODE_SESSION` expires.

### Master Index & Future Label Filtering
- **FR-13:** `scripts/build_index.py` **MUST** scan `easy/`, `med/`, `hard/` and regenerate root `README.md` (with summary counts and a searchable table) and `index.json` (structured metadata including `topicTags`).
- **FR-14:** Phase 1B **MUST** also run `build_index.py` on `push` to `main` (skipping CI loops with `[skip ci]`) so submissions pushed by the Phase 2 extension automatically appear in the root `README.md` and `index.json`.

---

## 4. Non-Functional Requirements
- **NFR-1 (Cost):** Total infrastructure, hosting, and API cost **MUST** be \$0/month.
- **NFR-2 (Rate Limiting):** Backfill requests **MUST** include a `1.5s–2.5s` polite delay between calls and exponential backoff on HTTP `429`/`5xx`.
- **NFR-3 (Security):** Secrets (`LEETCODE_SESSION`, `csrftoken`, GitHub PAT) **MUST NOT** be committed to Git, printed to stdout, or stored in `index.json`.
- **NFR-4 (Idempotency):** Re-running `sync.py` or `build_index.py` multiple times **MUST** produce zero duplicate commits or corrupted files.

---

## 5. Acceptance Criteria (Given / When / Then)
- **AC-1 (FR-1, FR-2):** *Given* a user with 57+ submissions including Python/C++ and pre-`2026-07-24` solves, *When* `sync.py` runs, *Then* only `Accepted` `Java` submissions on or after `2026-07-24 00:00:00 IST` are written.
- **AC-2 (FR-4, FR-5):** *Given* Problem #3 (`Medium`), *When* archived, *Then* it is placed at `med/0003-longest-substring-without-repeating-characters/Solution.java`.
- **AC-3 (FR-7, FR-8, FR-9):** *Given* an existing `Solution.java`, *When* an identical submission (even with `\r\n` differences) is processed, *Then* it is skipped; *When* an optimized Java solution is submitted, *Then* `Solution.java` is overwritten and committed.
- **AC-4 (FR-11):** *Given* an expired `LEETCODE_SESSION` in GitHub Actions, *When* the scheduled workflow runs, *Then* it exits cleanly, leaves repo files untouched, and creates 1 open GitHub Issue (or comments/skips if one is already open).
- **AC-5 (FR-12, FR-14):** *Given* Phase 2 extension pushes a new `Solution.java` + `README.md`, *When* the push lands on `main`, *Then* `build_index.py` updates root `README.md` and `index.json` without conflict.

---

## 6. Edge Cases
- **EC-1:** HTTP `429` / Cloudflare throttling during backfill → exponential backoff (`2s, 4s, 8s, 16s`) + local `.sync_checkpoint.json` (gitignored) to resume without re-fetching.
- **EC-2:** Missing `csrftoken` → `sync.py` performs an initial `GET https://leetcode.com/` with `LEETCODE_SESSION` to obtain `csrftoken` from response cookies automatically.
- **EC-3:** Concurrent push between Extension and GitHub Action → Extension uses GitHub Contents API `sha` optimistic locking (`409` → re-fetch `sha`, re-check hash, retry once); Action runs `git pull --rebase` before push.
- **EC-4:** Locked/Premium problem metadata → fallback to submission `title` and `title_slug` with empty `topicTags` instead of crashing.
- **EC-5:** Problem ID ≥ 10000 → `f"{int(id):04d}"` naturally formats as 5 digits without truncation.
- **EC-6:** Empty repo on first run → `sync.py` and `build_index.py` create `easy/`, `med/`, `hard/` only when needed (or with `.gitkeep`).

---

## 7. API Contracts

### LeetCode Endpoints Used
1. **Submissions List (Authenticated REST):**
   `GET https://leetcode.com/api/submissions/?offset={offset}&limit=20`
   Returns `{ submissions_dump: [{ id, question_id, title, title_slug, status_display, lang, timestamp, runtime, memory, code }], has_next: bool }`.
2. **Problem Metadata (GraphQL):**
   `POST https://leetcode.com/graphql` (`questionData($titleSlug: String!)`)
   Returns `{ data: { question: { questionFrontendId, title, titleSlug, difficulty, topicTags: [{ name, slug }] } } }`.

### GitHub Contents API (Phase 2 Extension)
- `GET /repos/{owner}/{repo}/contents/{path}` → `{ sha, content }` (base64) or `404`.
- `PUT /repos/{owner}/{repo}/contents/{path}` → `{ message, content, sha? }` → `200`/`201` or `409` (conflict).

---

## 8. Data Models

### `index.json` Entry Schema
| Field | Type | Constraints |
| :--- | :--- | :--- |
| `id` | `integer` | LeetCode frontend question ID (`> 0`) |
| `padded_id` | `string` | Zero-padded (`"0001"`) |
| `title` | `string` | Problem title |
| `slug` | `string` | URL slug |
| `difficulty` | `string` | `"Easy" \| "Medium" \| "Hard"` |
| `folder` | `string` | `"easy" \| "med" \| "hard"` |
| `path` | `string` | Relative path (e.g., `"easy/0001-two-sum"`) |
| `tags` | `string[]` | Official LeetCode `topicTags` |
| `runtime` | `string` | e.g., `"2 ms"` |
| `memory` | `string` | e.g., `"44.1 MB"` |
| `solved_at` | `string` | ISO-8601 IST timestamp |
| `code_sha256` | `string` | SHA-256 of normalized `Solution.java` |

---

## 9. Out of Scope
- **Non-Java languages** (Python, C++, JS, etc.) — excluded per user requirement.
- **Submissions before `2026-07-24 00:00:00 IST`** — excluded to omit copy-paste completions.
- **Paid LLM API calls** for code explanations — out of scope for v1 to keep cost strictly \$0; can be added later as an optional enhancement.
- **Multiple `Solution_v2.java` files** — overwritten in place; Git history tracks versions.
