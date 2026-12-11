"""Scan easy/, med/, hard/ and generate root README.md and index.json."""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
from typing import Any

try:
    from scripts.common import code_sha256, parse_problem_readme
except ImportError:
    from common import code_sha256, parse_problem_readme  # type: ignore

REPO_ROOT = Path(__file__).resolve().parent.parent
DIFFICULTY_DIRS = ("easy", "med", "hard")


def collect_problems(repo_root: Path) -> list[dict[str, Any]]:
    """Collect all archived problems ordered by difficulty & LeetCode ID."""
    entries: list[dict[str, Any]] = []
    for folder in DIFFICULTY_DIRS:
        base = repo_root / folder
        if not base.exists():
            continue
        for prob_dir in sorted(base.iterdir()):
            if not prob_dir.is_dir():
                continue
            sol_path = prob_dir / "Solution.java"
            readme_path = prob_dir / "README.md"
            if not sol_path.exists() or not readme_path.exists():
                continue

            parts = prob_dir.name.split("-", 1)
            if not parts[0].isdigit():
                continue
            qid = int(parts[0])
            slug = parts[1] if len(parts) > 1 else ""
            meta = parse_problem_readme(readme_path.read_text(encoding="utf-8"))
            sha = code_sha256(sol_path.read_text(encoding="utf-8"))

            entries.append(
                {
                    "id": qid,
                    "padded_id": f"{qid:04d}",
                    "title": meta["title"] or slug,
                    "slug": slug,
                    "difficulty": meta["difficulty"] or folder.capitalize(),
                    "folder": folder,
                    "path": f"{folder}/{prob_dir.name}",
                    "tags": meta["tags"],
                    "runtime": meta["runtime"],
                    "memory": meta["memory"],
                    "solved_at": meta["solved_at"],
                    "code_sha256": sha,
                }
            )

    entries.sort(key=lambda e: e["id"])
    return entries


def render_root_readme(entries: list[dict[str, Any]]) -> str:
    """Render the master README.md index with difficulty & topic tag summaries."""
    diff_counts = Counter(e["folder"] for e in entries)
    tag_counts = Counter(tag for e in entries for tag in e["tags"])

    lines = [
        "# LeetCode Java Solutions",
        "",
        "Automated archive of verified **Java** LeetCode solutions (`2026-07-24` IST onward), organized by difficulty and LeetCode order.",
        "",
        "## Summary",
        "",
        f"- **Total Solved:** {len(entries)}",
        f"- **Easy:** {diff_counts.get('easy', 0)} | **Medium:** {diff_counts.get('med', 0)} | **Hard:** {diff_counts.get('hard', 0)}",
        "",
    ]

    if tag_counts:
        lines.append("## Topic Tags")
        lines.append("")
        tag_badges = " · ".join(f"`{tag}` ({count})" for tag, count in tag_counts.most_common())
        lines.append(tag_badges)
        lines.append("")

    lines.extend(
        [
            "## Problems",
            "",
            "| # | Title | Difficulty | Topic Tags | Runtime | Memory | Solution |",
            "| :---: | :--- | :---: | :--- | :---: | :---: | :---: |",
        ]
    )

    for e in entries:
        tags_str = ", ".join(f"`{t}`" for t in e["tags"]) if e["tags"] else "—"
        sol_link = f"[Java](./{e['path']}/Solution.java)"
        doc_link = f"[{e['title']}](./{e['path']}/README.md)"
        lines.append(
            f"| {e['padded_id']} | {doc_link} | {e['difficulty']} | {tags_str} | {e['runtime']} | {e['memory']} | {sol_link} |"
        )

    lines.append("")
    return "\n".join(lines)


def build_index(repo_root: Path = REPO_ROOT) -> tuple[Path, Path, int]:
    """Rebuild index.json and README.md in repo_root."""
    entries = collect_problems(repo_root)
    index_path = repo_root / "index.json"
    readme_path = repo_root / "README.md"

    index_path.write_text(json.dumps(entries, indent=2) + "\n", encoding="utf-8")
    readme_path.write_text(render_root_readme(entries), encoding="utf-8")
    return (index_path, readme_path, len(entries))


if __name__ == "__main__":
    _, _, count = build_index(REPO_ROOT)
    print(f"Indexed {count} problems into README.md and index.json.")
