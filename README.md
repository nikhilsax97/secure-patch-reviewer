# Secure Patch Reviewer

A Python command-line tool that reviews the **added lines** in a unified Git diff and reports several security-sensitive code patterns. The rules are intentionally small and transparent so each finding can be inspected, tested, and challenged instead of treated as a black box.

## What It Checks

- Possible hardcoded passwords, API keys, secrets, and tokens
- Python `eval()` / `exec()` additions
- `subprocess` calls that enable `shell=True`
- Disabled TLS certificate verification (`verify=False`)
- Debug mode being enabled
- World-writable `chmod 777` style permissions

## Why a Diff Reviewer?

Security review is often about understanding **what changed**, not only scanning the final state of a repository. This project parses unified diffs, tracks new-file line numbers, applies explainable rules, assigns severity, and produces deterministic output that can be validated with tests.

## Installation

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[dev]'
```

## Usage

Review a saved patch:

```bash
patch-review examples/risky.patch
```

Review the current Git working-tree diff:

```bash
git diff | patch-review
```

Machine-readable output:

```bash
git diff | patch-review --json
```

By default the command returns a non-zero exit code when a `high` or `critical` finding exists. The threshold can be changed:

```bash
patch-review change.patch --fail-on critical
patch-review change.patch --fail-on any
patch-review change.patch --fail-on never
```

## Tests

```bash
pytest -q
```

The tests verify diff parsing, line-number tracking, individual review rules, safe patches, comment handling, and exit-code policy.

## Design Tradeoffs

This is a focused educational reviewer rather than a replacement for mature SAST tools. Pattern matching can produce false positives and cannot prove whether data is attacker-controlled. A production implementation would add AST parsing, language-aware rules, suppression controls, baseline management, and repository context.
