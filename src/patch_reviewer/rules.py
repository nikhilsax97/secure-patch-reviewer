from __future__ import annotations

from dataclasses import dataclass
import re

from .models import AddedLine, Finding


@dataclass(frozen=True)
class Rule:
    rule_id: str
    severity: str
    pattern: re.Pattern[str]
    message: str


RULES = [
    Rule(
        "PY-EVAL-EXEC",
        "high",
        re.compile(r"\b(?:eval|exec)\s*\("),
        "Dynamic code execution was added; validate whether untrusted input can reach it.",
    ),
    Rule(
        "PY-SUBPROCESS-SHELL",
        "high",
        re.compile(r"\bshell\s*=\s*True\b"),
        "A subprocess call enables shell execution, which can create command-injection risk.",
    ),
    Rule(
        "TLS-VERIFY-DISABLED",
        "high",
        re.compile(r"\bverify\s*=\s*False\b"),
        "TLS certificate verification appears to be disabled.",
    ),
    Rule(
        "DEBUG-ENABLED",
        "medium",
        re.compile(r"\bdebug\s*=\s*True\b", re.IGNORECASE),
        "Debug mode appears to be enabled and may expose sensitive runtime details.",
    ),
    Rule(
        "PERMISSIVE-CHMOD",
        "high",
        re.compile(r"(?:chmod\s+777|chmod\([^\n]*0?777)"),
        "World-writable permissions were added; verify that this access level is required.",
    ),
    Rule(
        "POSSIBLE-HARDCODED-SECRET",
        "critical",
        re.compile(
            r"(?i)\b(?:password|passwd|api[_-]?key|secret|token)\b\s*=\s*[\"'][^\"']{8,}[\"']"
        ),
        "A value that looks like a hardcoded secret was added to source code.",
    ),
]


def review_line(line: AddedLine) -> list[Finding]:
    stripped = line.text.strip()
    if not stripped or stripped.startswith("#"):
        return []

    findings: list[Finding] = []
    for rule in RULES:
        if rule.pattern.search(line.text):
            findings.append(
                Finding(
                    rule_id=rule.rule_id,
                    severity=rule.severity,
                    file_path=line.file_path,
                    line_number=line.line_number,
                    message=rule.message,
                    evidence=stripped[:180],
                )
            )
    return findings
