"""Backfill and incremental sync engine for LeetCode Java submissions via GraphQL."""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Any

import requests
from dotenv import load_dotenv

try:
    from scripts.common import (
        code_sha256,
        format_ist_iso,
        format_problem_dir,
        map_difficulty,
        normalize_code,
        render_problem_readme,
    )
except ImportError:  # Allow running directly as `python scripts/sync.py`
    from common import (  # type: ignore
        code_sha256,
        format_ist_iso,
        format_problem_dir,
        map_difficulty,
        normalize_code,
        render_problem_readme,
    )

EXIT_OK = 0
EXIT_AUTH_ERROR = 2

REPO_ROOT = Path(__file__).resolve().parent.parent
GRAPHQL_URL = "https://leetcode.com/graphql"

USER_STATUS_QUERY = """
query userStatus {
  userStatus {
    isSignedIn
    username
  }
}
"""

SUBMISSION_LIST_QUERY = """
query submissionList($offset: Int!, $limit: Int!) {
  submissionList(offset: $offset, limit: $limit) {
    hasNext
    submissions {
      id
      title
      titleSlug
      statusDisplay
      lang
      timestamp
      runtime
      memory
    }
  }
}
"""

SUBMISSION_DETAILS_QUERY = """
query submissionDetails($submissionId: Int!) {
  submissionDetails(submissionId: $submissionId) {
    code
    runtimeDisplay
    memoryDisplay
    timestamp
    question {
      questionFrontendId
      title
      titleSlug
      difficulty
      topicTags {
        name
      }
    }
  }
}
"""


class AuthError(Exception):
    """Raised when LeetCode returns 401/403 or unauthenticated session."""


class LeetCodeClient:
    """Authenticated LeetCode GraphQL client with backoff and polite delays."""

    def __init__(self, session_cookie: str, csrf_token: str = "", delay: float = 1.2) -> None:
        self.delay = delay
        self.session = requests.Session()
        self.session.cookies.set("LEETCODE_SESSION", session_cookie, domain=".leetcode.com")
        if csrf_token:
            self.session.cookies.set("csrftoken", csrf_token, domain=".leetcode.com")
        self.session.headers.update(
            {
                "User-Agent": (
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
                ),
                "Referer": "https://leetcode.com/",
                "Origin": "https://leetcode.com",
            }
        )

    def _graphql(self, query: str, variables: dict[str, Any] | None = None) -> dict[str, Any]:
        backoff = 2.0
        for attempt in range(5):
            csrf = self.session.cookies.get("csrftoken", "")
            headers = {"x-csrftoken": csrf} if csrf else {}
            resp = self.session.post(
                GRAPHQL_URL,
                json={"query": query, "variables": variables or {}},
                headers=headers,
                timeout=30,
            )
            if resp.status_code in (401, 403):
                raise AuthError(f"LeetCode authentication failed (HTTP {resp.status_code}).")
            if resp.status_code == 429 or resp.status_code >= 500:
                if attempt == 4:
                    resp.raise_for_status()
                time.sleep(backoff)
                backoff *= 2
                continue
            resp.raise_for_status()
            try:
                payload = resp.json()
            except ValueError as exc:
                raise AuthError("Non-JSON response from LeetCode GraphQL.") from exc
            if payload.get("errors") and not payload.get("data"):
                raise AuthError(f"LeetCode GraphQL error: {payload['errors']}")
            return payload.get("data") or {}
        raise RuntimeError("Unreachable retry loop exit")

    def verify_auth(self) -> str:
        """Verify LEETCODE_SESSION is active and return signed-in username."""
        data = self._graphql(USER_STATUS_QUERY)
        status = data.get("userStatus") or {}
        if not status.get("isSignedIn"):
            raise AuthError("LEETCODE_SESSION is expired or invalid (isSignedIn=false).")
        return str(status.get("username", ""))

    def fetch_submissions_since(self, window_start_ts: int) -> list[dict[str, Any]]:
        """Paginate submissionList backward until timestamp < window_start_ts."""
        self.verify_auth()
        collected: list[dict[str, Any]] = []
        offset = 0
        limit = 20

        while True:
            data = self._graphql(SUBMISSION_LIST_QUERY, {"offset": offset, "limit": limit})
            sub_list = data.get("submissionList")
            if sub_list is None:
                raise AuthError("Missing submissionList in GraphQL response.")
            dumps = sub_list.get("submissions") or []
            if not dumps:
                break

            reached_before_window = False
            for item in dumps:
                ts = int(item.get("timestamp", 0))
                if ts < window_start_ts:
                    reached_before_window = True
                    break
                collected.append(item)

            if reached_before_window or not sub_list.get("hasNext", False):
                break

            offset += limit
            time.sleep(self.delay)

        return collected

    def fetch_submission_details(self, submission_id: int | str) -> dict[str, Any]:
        """Fetch source code and question metadata for a single submission."""
        time.sleep(self.delay)
        data = self._graphql(SUBMISSION_DETAILS_QUERY, {"submissionId": int(submission_id)})
        details = data.get("submissionDetails")
        if not details or details.get("code") is None:
            raise RuntimeError(f"Missing submissionDetails for submission {submission_id}")
        return details


def filter_submissions(
    submissions: list[dict[str, Any]],
    window_start_ts: int,
    target_lang: str = "java",
) -> list[dict[str, Any]]:
    """Filter to Accepted target_lang submissions >= window_start_ts, sorted oldest -> newest."""
    filtered = [
        s
        for s in submissions
        if (s.get("statusDisplay") or s.get("status_display")) == "Accepted"
        and str(s.get("lang", "")).lower() == target_lang.lower()
        and int(s.get("timestamp", 0)) >= window_start_ts
    ]
    filtered.sort(key=lambda s: int(s.get("timestamp", 0)))
    return filtered


def apply_submission(
    repo_root: Path,
    sub: dict[str, Any],
    meta: dict[str, Any],
    dry_run: bool = False,
) -> tuple[str, Path]:
    """Write Solution.java & README.md if code hash changed. Returns (action, problem_dir)."""
    diff_folder = map_difficulty(meta["difficulty"])
    prob_folder_name = format_problem_dir(meta["questionFrontendId"], meta["titleSlug"])
    prob_dir = repo_root / diff_folder / prob_folder_name
    sol_path = prob_dir / "Solution.java"
    readme_path = prob_dir / "README.md"

    incoming_code = normalize_code(sub["code"])
    incoming_hash = code_sha256(incoming_code)

    if sol_path.exists():
        existing_hash = code_sha256(sol_path.read_text(encoding="utf-8"))
        if existing_hash == incoming_hash:
            return ("skipped", prob_dir)
        action = "updated"
    else:
        action = "added"

    if not dry_run:
        prob_dir.mkdir(parents=True, exist_ok=True)
        sol_path.write_text(incoming_code, encoding="utf-8")
        readme_content = render_problem_readme(
            question_id=meta["questionFrontendId"],
            title=meta["title"],
            title_slug=meta["titleSlug"],
            difficulty=meta["difficulty"],
            topic_tags=meta["topicTags"],
            runtime=sub.get("runtimeDisplay") or sub.get("runtime") or "N/A",
            memory=sub.get("memoryDisplay") or sub.get("memory") or "N/A",
            solved_at_ist=format_ist_iso(int(sub["timestamp"])),
        )
        readme_path.write_text(readme_content, encoding="utf-8")

    return (action, prob_dir)


def git_commit_problem(repo_root: Path, prob_dir: Path, action: str, runtime: str, memory: str) -> None:
    """Stage and commit a single problem folder change in chronological order."""
    rel = prob_dir.relative_to(repo_root).as_posix()
    subprocess.run(["git", "add", rel], cwd=repo_root, check=True)
    verb = "Add" if action == "added" else "Optimize"
    msg = f"{verb} {prob_dir.name} (Java) - {runtime}, {memory}"
    subprocess.run(["git", "commit", "-m", msg], cwd=repo_root, check=True)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Sync LeetCode Java submissions to repo.")
    parser.add_argument("--dry-run", action="store_true", help="Preview changes without writing files.")
    parser.add_argument("--commit-each", action="store_true", help="Commit each problem change in chronological order.")
    return parser.parse_args()


def main() -> int:
    load_dotenv(REPO_ROOT / ".env")
    args = parse_args()

    session_cookie = os.getenv("LEETCODE_SESSION", "").strip()
    if not session_cookie:
        print("ERROR: LEETCODE_SESSION environment variable is not set.", file=sys.stderr)
        return EXIT_AUTH_ERROR

    window_start_str = os.getenv("WINDOW_START", "2026-07-24T00:00:00+05:30").strip()
    window_start_ts = int(datetime.fromisoformat(window_start_str).timestamp())
    target_lang = os.getenv("TARGET_LANG", "java").strip()

    client = LeetCodeClient(session_cookie=session_cookie, csrf_token=os.getenv("LEETCODE_CSRF", "").strip())

    try:
        raw_subs = client.fetch_submissions_since(window_start_ts)
        filtered = filter_submissions(raw_subs, window_start_ts, target_lang=target_lang)
        print(f"Fetched {len(raw_subs)} submissions in window; {len(filtered)} Accepted {target_lang} submissions.")

        counts = {"added": 0, "updated": 0, "skipped": 0}
        seen_hashes: dict[str, str] = {}

        for sub in filtered:
            details = client.fetch_submission_details(sub["id"])
            q = details.get("question") or {}
            meta = {
                "questionFrontendId": q.get("questionFrontendId") or sub.get("id"),
                "title": q.get("title") or sub.get("title", sub["titleSlug"]),
                "titleSlug": q.get("titleSlug") or sub["titleSlug"],
                "difficulty": q.get("difficulty") or "Medium",
                "topicTags": [t["name"] for t in q.get("topicTags", [])],
            }
            enriched_sub = {
                **sub,
                "code": details["code"],
                "runtimeDisplay": details.get("runtimeDisplay") or sub.get("runtime", "N/A"),
                "memoryDisplay": details.get("memoryDisplay") or sub.get("memory", "N/A"),
            }

            if args.dry_run:
                h = code_sha256(enriched_sub["code"])
                diff_folder = map_difficulty(meta["difficulty"])
                prob_dir = REPO_ROOT / diff_folder / format_problem_dir(meta["questionFrontendId"], meta["titleSlug"])
                sol_path = prob_dir / "Solution.java"
                slug = meta["titleSlug"]
                prev_h = seen_hashes.get(slug) or (
                    code_sha256(sol_path.read_text(encoding="utf-8")) if sol_path.exists() else None
                )
                if prev_h == h:
                    action = "skipped"
                elif prev_h is None:
                    action = "added"
                else:
                    action = "updated"
                seen_hashes[slug] = h
            else:
                action, prob_dir = apply_submission(REPO_ROOT, enriched_sub, meta, dry_run=False)
                if args.commit_each and action in ("added", "updated"):
                    git_commit_problem(
                        REPO_ROOT,
                        prob_dir,
                        action,
                        enriched_sub["runtimeDisplay"],
                        enriched_sub["memoryDisplay"],
                    )

            counts[action] += 1
            print(f"  [{action.upper():7}] {prob_dir.relative_to(REPO_ROOT).as_posix()}")

        print(f"Summary: added={counts['added']}, updated={counts['updated']}, skipped={counts['skipped']}")
        return EXIT_OK
    except AuthError as exc:
        print(f"AUTH_ERROR: {exc}", file=sys.stderr)
        return EXIT_AUTH_ERROR


if __name__ == "__main__":
    sys.exit(main())
