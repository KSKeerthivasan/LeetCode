# Architecture Plan (`plan.md`)

## 1. System Overview
The system splits **historical backfill + index maintenance** (Python + GitHub Actions) from **real-time future capture** (Browser Extension) so that:
1. All filtered historical Java solutions (`2026-07-24` IST → present) are cleanly archived in LeetCode order.
2. Future submissions sync instantly without failing when LeetCode cookies expire.
3. The entire stack costs **\$0/month**.

```mermaid
flowchart TD
    subgraph Local["Phase 1A: Local Backfill (One-Time)"]
        LC_API["LeetCode /api/submissions/ & /graphql"] -->|LEETCODE_SESSION| SYNC["scripts/sync.py"]
        SYNC -->|Normalize & SHA-256 Check| REPO_FILES["easy/, med/, hard/<id>-<slug>/"]
        SYNC --> IDX["scripts/build_index.py"]
        IDX --> ROOT["Root README.md & index.json"]
    end

    subgraph CI["Phase 1B: GitHub Actions"]
        CRON["Schedule (12h) / Push to main"] --> WF[".github/workflows/sync.yml"]
        WF -->|On Cron: pull & sync| SYNC
        WF -->|401/403 Cookie Expired| ISSUE["Auto-open 1 GitHub Issue"]
        WF -->|On Push / Sync| IDX
    end

    subgraph Ext["Phase 2: Chrome/Edge Extension"]
        SUB["User Submits Java AC on leetcode.com"] --> EXT["extension/ (Content + Background SW)"]
        EXT -->|Same SHA-256 & README Template| GH_API["GitHub Contents API (PAT)"]
        GH_API -->|Triggers on: push| CRON
    end
```

---

## 2. Concurrency & Conflict Resolution Flow
To prevent overwrites or format drift between the GitHub Action and Browser Extension:

```mermaid
sequenceDiagram
    participant Ext as Browser Extension
    participant GH as GitHub Repo (main)
    participant GHA as GitHub Action (sync.yml)

    Note over Ext,GHA: Both use identical normalize() + SHA-256 + README template
    Ext->>GH: GET /contents/med/0003-.../Solution.java (fetch sha + content)
    Ext->>Ext: Compare normalized SHA-256
    alt Hash matches
        Ext-->>Ext: Skip (no commit)
    else Hash differs
        Ext->>GH: PUT /contents/... (with sha optimistic lock)
        alt 409 Conflict (concurrent Action push)
            Ext->>GH: Re-fetch sha & content, re-check hash, retry once
        end
    end
    GH->>GHA: Triggers on: push -> runs build_index.py ([skip ci])
    Note over GHA: Root README.md & index.json updated by build_index.py ONLY
```

---

## 3. Architectural Decision Records (ADRs)

### ADR-1: Phased Hybrid Sync (Python + GitHub Actions + Browser Extension)
- **Context:** LeetCode's login is protected by anti-bot/CAPTCHA checks, so `LEETCODE_SESSION` cannot be auto-renewed by a headless cloud job.
- **Options Considered:**
  1. GitHub Actions only (requires periodic manual cookie refresh).
  2. Browser Extension only (cannot easily backfill 57+ historical problems with date-window filtering).
  3. **Hybrid:** Python script (`sync.py`) for backfill + scheduled fallback, paired with a Browser Extension (`extension/`) for zero-expiry ongoing sync.
- **Decision:** Option 3 (Hybrid).
- **Trade-offs:** Slightly more initial setup (loading an unpacked extension once), but eliminates permanent breakage from cookie expiry.

### ADR-2: Single Source of Truth for Root `README.md` & `index.json`
- **Context:** If both `sync.py` and the Browser Extension rewrite the root `README.md`, concurrent pushes will cause merge conflicts and formatting drift.
- **Decision:** Only `scripts/build_index.py` writes root `README.md` and `index.json`. The Browser Extension only touches `<difficulty>/<id>-<slug>/Solution.java` and `README.md`, and GitHub Actions runs `build_index.py` automatically on `push`.
- **Trade-offs:** Root `README.md` updates ~15–30 seconds after an extension push instead of in the same commit, which is negligible and completely eliminates conflicts.

### ADR-3: Normalized SHA-256 Deduplication & In-Place Overwrite
- **Context:** The user wants no exact-code duplicates, but wants optimized Java re-submissions to be captured cleanly.
- **Decision:** Normalize `\r\n` → `\n` and strip trailing line whitespace before hashing. Skip identical hashes; overwrite `Solution.java` on different hashes.
- **Trade-offs:** Only the latest optimized solution is visible in the folder tree, while Git commit history preserves all prior versions.

### ADR-4: Canonical Per-Problem `README.md` Template
- **Context:** User wants each problem folder to explain the method/tags (`Two Pointers`, `Sliding Window`, etc.) at \$0 cost.
- **Decision:** Both `sync.py` and `extension/` render the exact same Markdown template populated from LeetCode's GraphQL `topicTags`, difficulty, link, runtime, memory, and timestamp.
- **Trade-offs:** Uses official LeetCode topic tags rather than LLM-generated prose; easily extensible later by adding an optional `## Approach` generator.

---

## 4. Target Directory Layout (`E:\ME\LeetCode`)
```text
E:\ME\LeetCode\
├── AGENTS.md
├── CLAUDE.md
├── spec.md
├── plan.md
├── task.md
├── .gitignore
├── .env.example
├── requirements.txt
├── README.md                  # Generated by build_index.py
├── index.json                 # Generated by build_index.py
├── .github/
│   └── workflows/
│       └── sync.yml
├── scripts/
│   ├── __init__.py
│   ├── common.py              # Shared normalize(), sha256(), slugify(), README template
│   ├── sync.py                # LeetCode API client + backfill & incremental sync
│   └── build_index.py         # Scans easy/, med/, hard/ -> root README.md + index.json
├── tests/
│   └── test_sync.py           # Unit tests for filtering, hashing, mapping, README rendering
├── extension/
│   ├── manifest.json          # MV3 Chrome/Edge extension
│   ├── content.js             # Detects Accepted Java submission on leetcode.com
│   ├── background.js          # Pushes Solution.java + README.md via GitHub Contents API
│   └── popup.html / popup.js  # Configure GitHub PAT & repo settings locally
├── easy/
├── med/
└── hard/
```
