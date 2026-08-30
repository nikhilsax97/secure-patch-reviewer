from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class AddedLine:
    file_path: str
    line_number: int
    text: str


@dataclass(frozen=True)
class Finding:
    rule_id: str
    severity: str
    file_path: str
    line_number: int
    message: str
    evidence: str

    def to_dict(self) -> dict[str, object]:
        return {
            "rule_id": self.rule_id,
            "severity": self.severity,
            "file": self.file_path,
            "line": self.line_number,
            "message": self.message,
            "evidence": self.evidence,
        }
