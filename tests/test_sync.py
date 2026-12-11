"""Unit tests for LeetCode Java sync & index builder."""

from __future__ import annotations

from pathlib import Path

from scripts.build_index import build_index, collect_problems
from scripts.common import (
    code_sha256,
    format_problem_dir,
    map_difficulty,
    normalize_code,
    parse_problem_readme,
    render_problem_readme,
)
from scripts.sync import apply_submission, filter_submissions


def test_normalize_and_hash_ignores_crlf_and_trailing_spaces() -> None:
    unix_code = "class Solution {\n    int x = 1;\n}\n"
    win_code = "class Solution {   \r\n    int x = 1;  \r\n}\r\n\r\n"
    assert normalize_code(unix_code) == normalize_code(win_code)
    assert code_sha256(unix_code) == code_sha256(win_code)


def test_difficulty_mapping_and_padding() -> None:
    assert map_difficulty("Easy") == "easy"
    assert map_difficulty("Medium") == "med"
    assert map_difficulty("Hard") == "hard"
    assert format_problem_dir(1, "two-sum") == "0001-two-sum"
    assert format_problem_dir(10472, "big-problem") == "10472-big-problem"


def test_filter_submissions_window_lang_status_and_order() -> None:
    window_start = 1784831400  # 2026-07-24 00:00:00 IST
    subs = [
        {"id": 1, "lang": "java", "status_display": "Accepted", "timestamp": window_start - 10, "code": "old"},
        {"id": 2, "lang": "python3", "status_display": "Accepted", "timestamp": window_start + 100, "code": "py"},
        {"id": 3, "lang": "java", "status_display": "Wrong Answer", "timestamp": window_start + 200, "code": "wa"},
        {"id": 4, "lang": "java", "status_display": "Accepted", "timestamp": window_start + 500, "code": "newer"},
        {"id": 5, "lang": "java", "status_display": "Accepted", "timestamp": window_start + 300, "code": "older"},
    ]
    result = filter_submissions(subs, window_start_ts=window_start, target_lang="java")
    assert [s["id"] for s in result] == [5, 4]


def test_apply_submission_dedup_and_optimization_overwrite(tmp_path: Path) -> None:
    meta = {
        "questionFrontendId": "3",
        "title": "Longest Substring Without Repeating Characters",
        "titleSlug": "longest-substring-without-repeating-characters",
        "difficulty": "Medium",
        "topicTags": ["Hash Table", "String", "Sliding Window"],
    }
    sub_v1 = {
        "timestamp": 1785000000,
        "runtime": "12 ms",
        "memory": "45.0 MB",
        "code": "class Solution {\n    // v1\n}\n",
    }
    sub_v1_crlf = {
        "timestamp": 1785000100,
        "runtime": "12 ms",
        "memory": "45.0 MB",
        "code": "class Solution {  \r\n    // v1\r\n}\r\n",
    }
    sub_v2 = {
        "timestamp": 1785000200,
        "runtime": "4 ms",
        "memory": "44.2 MB",
        "code": "class Solution {\n    // v2 optimized\n}\n",
    }

    action1, prob_dir = apply_submission(tmp_path, sub_v1, meta)
    assert action1 == "added"
    assert prob_dir == tmp_path / "med" / "0003-longest-substring-without-repeating-characters"

    action_dup, _ = apply_submission(tmp_path, sub_v1_crlf, meta)
    assert action_dup == "skipped"

    action_opt, _ = apply_submission(tmp_path, sub_v2, meta)
    assert action_opt == "updated"
    assert "v2 optimized" in (prob_dir / "Solution.java").read_text(encoding="utf-8")


def test_readme_roundtrip_and_build_index(tmp_path: Path) -> None:
    for qid, slug, diff, tags in [
        ("42", "trapping-rain-water", "Hard", ["Array", "Two Pointers"]),
        ("1", "two-sum", "Easy", ["Array", "Hash Table"]),
    ]:
        meta = {
            "questionFrontendId": qid,
            "title": slug.replace("-", " ").title(),
            "titleSlug": slug,
            "difficulty": diff,
            "topicTags": tags,
        }
        sub = {"timestamp": 1785000000, "runtime": "2 ms", "memory": "44 MB", "code": "class Solution {}"}
        apply_submission(tmp_path, sub, meta)

    _, readme_path, count = build_index(tmp_path)
    assert count == 2
    entries = collect_problems(tmp_path)
    assert [e["id"] for e in entries] == [1, 42]
    root_md = readme_path.read_text(encoding="utf-8")
    assert "**Easy:** 1 | **Medium:** 0 | **Hard:** 1" in root_md
    assert "`Two Pointers`" in root_md

    parsed = parse_problem_readme(
        render_problem_readme(1, "Two Sum", "two-sum", "Easy", ["Array", "Hash Table"], "1 ms", "43 MB", "2026-08-01T10:00:00+05:30")
    )
    assert parsed["tags"] == ["Array", "Hash Table"]
    assert parsed["difficulty"] == "Easy"
