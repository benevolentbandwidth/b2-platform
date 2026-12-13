"""Short, case-specific decision reports derived from the full handoff JSON."""

from __future__ import annotations

from datetime import datetime
from typing import Any

_MISSING = "Not recorded"


def _text(value: Any) -> str:
    if value is None:
        return _MISSING
    return " ".join(str(value).split()) or _MISSING


def _date(value: Any) -> str:
    try:
        submitted = datetime.fromisoformat(value)
    except (TypeError, ValueError):
        return _MISSING
    return f"{submitted.day} {submitted:%B %Y}"


def _review_lines(document: dict[str, Any]) -> list[str]:
    # The pipeline already includes contributing fraud findings and check
    # failures in review_reasons. Unrelated skipped checks aren't reasons.
    reasons = document.get("review_reasons") or []
    story = document.get("story_check") or {}
    mismatches = story.get("mismatches") or []
    lines = ["WHY THIS CASE WAS FLAGGED", ""]
    unique = dict.fromkeys(_text(reason) for reason in reasons if reason)
    for number, reason in enumerate(unique, start=1):
        lines.append(f"{number}. {reason[0].upper()}{reason[1:]}")
    if not unique:
        lines.append("No specific review reason was recorded.")

    # Show the recorded differences as evidence, without attributing the
    # decision to a mismatch that may not have triggered it.
    differences = [item for item in dict.fromkeys(map(_text, mismatches)) if item not in unique]
    if differences:
        lines.extend(["", "DIFFERENCES BETWEEN THE ACCOUNT AND THE CERTIFICATE"])
        lines.extend(f"- {item}" for item in differences)
    return lines


def render_report(document: dict[str, Any]) -> str:
    """Summarize the current decision only. Earlier cases remain in the JSON."""
    decision = document.get("decision")
    if decision == "accepted":
        heading = "VERIFICATION ACCEPTED"
        result = ["RESULT", "", "The certificate met the automatic acceptance criteria."]
        review = "No"
    elif decision == "needs_review":
        heading = "HUMAN REVIEW REQUIRED"
        result = _review_lines(document)
        review = "Yes"
    else:
        heading = "CERTIFICATE VERIFICATION"
        result = ["RESULT", "", "No recognized decision was recorded."]
        review = _MISSING

    score = document.get("score")
    lines = [
        heading,
        "",
        f"Case: {_text(document.get('case_reference'))}",
        f"Date: {_date(document.get('submitted_at'))}",
        f"Score: {_text(score) + '/100' if score is not None else _MISSING}",
        "",
        *result,
        "",
        f"Human review required: {review}",
    ]
    return "\n".join(lines) + "\n"
