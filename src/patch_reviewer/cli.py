from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

from .reviewer import review_diff


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Review a unified diff for common security-risk patterns.")
    parser.add_argument("diff_file", nargs="?", type=Path, help="Diff file; omit to read stdin")
    parser.add_argument("--json", action="store_true", help="Emit JSON output")
    parser.add_argument(
        "--fail-on",
        choices=["critical", "high", "medium", "any", "never"],
        default="high",
        help="Choose which findings produce a non-zero exit code",
    )
    return parser


def should_fail(severity: str, policy: str) -> bool:
    if policy == "never":
        return False
    if policy == "any":
        return True
    rank = {"critical": 3, "high": 2, "medium": 1, "low": 0}
    return rank.get(severity, -1) >= rank[policy]


def main() -> int:
    args = build_parser().parse_args()
    try:
        diff_text = (
            args.diff_file.read_text(encoding="utf-8")
            if args.diff_file is not None
            else sys.stdin.read()
        )
    except OSError as exc:
        raise SystemExit(str(exc)) from exc

    findings = review_diff(diff_text)
    if args.json:
        print(json.dumps([finding.to_dict() for finding in findings], indent=2))
    else:
        print(f"Findings: {len(findings)}")
        for finding in findings:
            print(
                f"[{finding.severity.upper()}] {finding.rule_id} "
                f"{finding.file_path}:{finding.line_number} - {finding.message}"
            )
            print(f"  {finding.evidence}")

    return 1 if any(should_fail(f.severity, args.fail_on) for f in findings) else 0


if __name__ == "__main__":
    raise SystemExit(main())
