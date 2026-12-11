"""Shared utilities for LeetCode Java solution archival and indexing."""

from __future__ import annotations

import hashlib
import re
from datetime import datetime, timezone, timedelta
from typing import Any

IST = timezone(timedelta(hours=5, minutes=30))

DIFFICULTY_MAP: dict[str, str] = {
    "Easy": "easy",
    "Medium": "med",
    "Hard": "hard",
}


def normalize_code(code: str) -> str:
    """Normalize line endings and trailing whitespace per line for stable hashing."""
    lines = code.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    stripped = [line.rstrip() for line in lines]
    while stripped and stripped[-1] == "":
        stripped.pop()
    return "\n".join(stripped) + "\n" if stripped else ""


def code_sha256(code: str) -> str:
    """Return SHA-256 hex digest of normalized source code."""
    return hashlib.sha256(normalize_code(code).encode("utf-8")).hexdigest()


def map_difficulty(difficulty: str) -> str:
    """Map LeetCode difficulty ('Easy', 'Medium', 'Hard') to repo folder name."""
    if difficulty not in DIFFICULTY_MAP:
        raise ValueError(f"Unsupported difficulty: {difficulty!r}")
    return DIFFICULTY_MAP[difficulty]


def format_problem_dir(question_id: int | str, title_slug: str) -> str:
    """Format zero-padded LeetCode directory name, e.g. '0001-two-sum'."""
    qid = int(str(question_id).strip())
    slug = re.sub(r"[^a-z0-9-]+", "-", title_slug.strip().lower()).strip("-")
    return f"{qid:04d}-{slug}"


def format_ist_iso(unix_timestamp: int | float) -> str:
    """Convert Unix timestamp to ISO-8601 string in IST (+05:30)."""
    dt = datetime.fromtimestamp(float(unix_timestamp), tz=IST)
    return dt.isoformat(timespec="seconds")


def render_problem_readme(
    question_id: int | str,
    title: str,
    title_slug: str,
    difficulty: str,
    topic_tags: list[str],
    runtime: str,
    memory: str,
    solved_at_ist: str,
) -> str:
    """Render the canonical per-problem README.md shared with the browser extension."""
    qid = int(str(question_id).strip())
    url = f"https://leetcode.com/problems/{title_slug}/"
    tags_md = ", ".join(f"`{t}`" for t in topic_tags) if topic_tags else "`Uncategorized`"
    tags_bold = ", ".join(f"**{t}**" for t in topic_tags) if topic_tags else "**Uncategorized**"
    tags_comment = ", ".join(topic_tags) if topic_tags else "Uncategorized"

    return (
        f"# {qid}. {title}\n\n"
        f"- **Problem:** [{qid}. {title}]({url})\n"
        f"- **Difficulty:** {difficulty}\n"
        f"- **Topic Tags:** {tags_md}\n"
        f"- **Language:** Java\n"
        f"- **Runtime:** {runtime or 'N/A'}\n"
        f"- **Memory:** {memory or 'N/A'}\n"
        f"- **Solved At (IST):** {solved_at_ist}\n\n"
        f"## Approach & Methods\n"
        f"<!-- Tags: {tags_comment} -->\n"
        f"This solution uses the techniques tagged for this problem: {tags_bold}.\n"
    )


def parse_problem_readme(content: str) -> dict[str, Any]:
    """Extract structured metadata from a canonical per-problem README.md."""
    data: dict[str, Any] = {
        "title": "",
        "url": "",
        "difficulty": "",
        "tags": [],
        "runtime": "",
        "memory": "",
        "solved_at": "",
    }
    heading_match = re.search(r"^#\s+\d+\.\s+(.+)$", content, re.MULTILINE)
    if heading_match:
        data["title"] = heading_match.group(1).strip()

    url_match = re.search(r"\*\*Problem:\*\*\s+\[[^\]]+\]\(([^)]+)\)", content)
    if url_match:
        data["url"] = url_match.group(1).strip()

    diff_match = re.search(r"\*\*Difficulty:\*\*\s+(.+)$", content, re.MULTILINE)
    if diff_match:
        data["difficulty"] = diff_match.group(1).strip()

    tags_match = re.search(r"\*\*Topic Tags:\*\*\s+(.+)$", content, re.MULTILINE)
    if tags_match:
        raw_tags = re.findall(r"`([^`]+)`", tags_match.group(1))
        data["tags"] = [t for t in raw_tags if t != "Uncategorized"]

    rt_match = re.search(r"\*\*Runtime:\*\*\s+(.+)$", content, re.MULTILINE)
    if rt_match:
        data["runtime"] = rt_match.group(1).strip()

    mem_match = re.search(r"\*\*Memory:\*\*\s+(.+)$", content, re.MULTILINE)
    if mem_match:
        data["memory"] = mem_match.group(1).strip()

    dt_match = re.search(r"\*\*Solved At \(IST\):\*\*\s+(.+)$", content, re.MULTILINE)
    if dt_match:
        data["solved_at"] = dt_match.group(1).strip()

    return data
