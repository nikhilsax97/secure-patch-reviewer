from __future__ import annotations

from .diff_parser import parse_added_lines
from .models import Finding
from .rules import review_line

SEVERITY_ORDER = {"critical": 0, "high": 1, "medium": 2, "low": 3}


def review_diff(diff_text: str) -> list[Finding]:
    """Review added lines in a unified diff using transparent security rules."""

    findings = [
        finding
        for line in parse_added_lines(diff_text)
        for finding in review_line(line)
    ]
    return sorted(
        findings,
        key=lambda finding: (
            SEVERITY_ORDER.get(finding.severity, 99),
            finding.file_path,
            finding.line_number,
            finding.rule_id,
        ),
    )
