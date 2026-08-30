from __future__ import annotations

import re

from .models import AddedLine

HUNK_RE = re.compile(r"^@@ -\d+(?:,\d+)? \+(?P<start>\d+)(?:,(?P<count>\d+))? @@")


def parse_added_lines(diff_text: str) -> list[AddedLine]:
    """Return added source lines and their new-file line numbers from a unified diff."""

    current_file = "<unknown>"
    new_line_number: int | None = None
    added: list[AddedLine] = []

    for raw_line in diff_text.splitlines():
        if raw_line.startswith("+++ "):
            path = raw_line[4:].strip()
            current_file = path[2:] if path.startswith("b/") else path
            continue

        hunk = HUNK_RE.match(raw_line)
        if hunk:
            new_line_number = int(hunk.group("start"))
            continue

        if new_line_number is None:
            continue

        if raw_line.startswith("+") and not raw_line.startswith("+++"):
            added.append(
                AddedLine(
                    file_path=current_file,
                    line_number=new_line_number,
                    text=raw_line[1:],
                )
            )
            new_line_number += 1
        elif raw_line.startswith("-") and not raw_line.startswith("---"):
            # Removed lines do not advance the new-file line number.
            continue
        elif raw_line.startswith("\\ No newline at end of file"):
            continue
        else:
            new_line_number += 1

    return added
