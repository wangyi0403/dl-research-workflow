"""Diff two deep-review issue bundles for re-audit style comparisons."""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path


def load_issues(path: Path) -> list[dict]:
    """Load issue bundle JSON from a file path."""
    return json.loads(path.read_text(encoding="utf-8"))


_SEVERITY_RANK = {"minor": 1, "moderate": 2, "major": 3, "critical": 4}


def compare_severity(previous: str | None, current: str | None, *, matched: bool) -> dict:
    """Report observed movement without treating a screening label as repair evidence."""
    old = _SEVERITY_RANK.get(str(previous).strip().lower())
    new = _SEVERITY_RANK.get(str(current).strip().lower())
    if not matched:
        change, status = "NOT_REPORTED", "UNKNOWN"
        note = "Verify comparable review coverage and inspect the actual repair."
    elif old is None or new is None:
        change, status = "UNRANKED", "UNKNOWN"
        note = "Check the matching finding and the missing or unsupported severity."
    else:
        change = "INCREASED" if new > old else "DECREASED" if new < old else "UNCHANGED"
        # Keep the historical status codes for consumers of both re-audit outputs.
        status = "PARTIALLY_ADDRESSED" if new < old else "NOT_ADDRESSED"
        note = "Verify the same underlying issue and inspect the changed evidence before judging repair or regression."
    return {"severity_change": change, "status": status, "verification_required": True,
            "verification_note": note}


def _key(issue: dict) -> str:
    return str(issue.get("root_cause_key") or "").strip() or str(issue.get("title") or "").strip()


def _anchor(issue: dict) -> tuple:
    """Keep distinct consequences of one cause separate across review rounds."""
    return (issue.get("comment_type"), issue.get("source_section"), issue.get("quote") or issue.get("title"))


def diff_issues(previous: list[dict], current: list[dict]) -> dict:
    """Compare issue bundles by stable root cause, disambiguating repeated keys."""
    suggestions = [item for item in current if item.get("type") == "suggestion"]
    previous = [item for item in previous if item.get("type") != "suggestion"]
    current = [item for item in current if item.get("type") != "suggestion"]
    prior_counts = Counter(map(_key, previous))
    by_key: dict[str, list[int]] = defaultdict(list)
    for index, item in enumerate(current):
        if key := _key(item):
            by_key[key].append(index)
    matched_indices: set[int] = set()
    statuses: list[dict] = []

    for old_issue in previous:
        key = _key(old_issue)
        candidates = by_key.get(key, [])
        if prior_counts[key] > 1 or len(candidates) > 1:
            candidates = [i for i in candidates if _anchor(current[i]) == _anchor(old_issue)]
        matched = len(candidates) == 1 and candidates[0] not in matched_indices
        if matched:
            matched_indices.add(candidates[0])
        new_issue = current[candidates[0]] if matched else {}
        statuses.append(
            {
                "root_cause_key": key,
                "title": old_issue.get("title"),
                "previous_severity": old_issue.get("severity"),
                "current_severity": new_issue.get("severity"),
                **compare_severity(old_issue.get("severity"), new_issue.get("severity"), matched=matched),
            }
        )

    new_items = [item for i, item in enumerate(current) if i not in matched_indices]
    return {"statuses": statuses, "new_issues": new_items, "optional_suggestions": suggestions}


def main() -> int:
    parser = argparse.ArgumentParser(description="Diff two deep-review issue bundle files")
    parser.add_argument("previous", help="Path to old final_issues.json")
    parser.add_argument("current", help="Path to new final_issues.json")
    args = parser.parse_args()

    diff = diff_issues(load_issues(Path(args.previous)), load_issues(Path(args.current)))
    print(json.dumps(diff, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
