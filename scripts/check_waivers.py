#!/usr/bin/env python3
"""Audit .ci-waivers.yml and inline suppression comments for justification & expiry.

Every waiver entry in .ci-waivers.yml must specify:
  - id: non-empty rule ID (e.g. CKV_ANSIBLE_1, yaml[truthy], custom)
  - scope: file path or glob covered by the waiver
  - justification: >= 15 characters explaining why it is required for Yabe range
  - owner: GitHub handle starting with '@' (e.g. @server2090)
  - expires: ISO date YYYY-MM-DD strictly today or in the future

Also scans tracked files for inline suppressions:
  - `# checkov:skip=...`
  - `# nosemgrep:...`
  - `# noqa:...` (ansible-lint / flake8 / yamllint)
  - `# yamllint disable`
  - `SuppressMessageAttribute` (PSScriptAnalyzer)
Each inline suppression must either include a justification token (`:` / `--` / `reason` / `Justification`)
or match an active, non-expired entry in .ci-waivers.yml.
"""

from __future__ import annotations

import datetime as dt
import fnmatch
import pathlib
import re
import subprocess
import sys
from typing import Any

REQUIRED_FIELDS = ("id", "scope", "justification", "owner", "expires")

INLINE_PATTERNS = [
    ("checkov", re.compile(r"#\s*checkov:skip=([^\s:]+)(.*)$")),
    ("semgrep", re.compile(r"#\s*nosemgrep:\s*([^\s#]+)(.*)$")),
    ("noqa", re.compile(r"#\s*noqa:\s*([^\s#]+)(.*)$")),
    ("yamllint", re.compile(r"#\s*(yamllint\s+disable(?:-line|-file)?)(.*)$")),
    ("psscriptanalyzer", re.compile(r"SuppressMessageAttribute\(['\"]([^'\"]+)['\"](.*)\)")),
]

SKIP_PATHS = ("_yabe_ci/", ".git/", "__pycache__/", "scripts/check_waivers.py", "WAIVER_PROCESS.md")
SELF_DOC_SUFFIXES = (".md", ".example", ".template", ".pyc", ".pyo")


def parse_waivers_yaml(path: pathlib.Path) -> list[dict[str, Any]]:
    """Parse .ci-waivers.yml using PyYAML if available, else minimal strict parser."""
    text = path.read_text(encoding="utf-8")
    try:
        import yaml

        data = yaml.safe_load(text) or {}
        if not isinstance(data, dict):
            raise ValueError(".ci-waivers.yml root must be a mapping with a 'waivers:' list.")
        waivers = data.get("waivers", [])
        if waivers is None:
            return []
        if not isinstance(waivers, list):
            raise ValueError("'waivers:' must be a YAML list.")
        return waivers
    except ImportError:
        waivers: list[dict[str, Any]] = []
        current: dict[str, Any] | None = None
        for raw in text.splitlines():
            line = raw.split("#", 1)[0].rstrip()
            if not line.strip() or line.strip() == "waivers:" or line.strip() == "---":
                continue
            if line.strip() == "waivers: []":
                return []
            if re.match(r"^\s*-\s+", line):
                if current is not None:
                    waivers.append(current)
                current = {}
                rest = re.sub(r"^\s*-\s+", "", line)
                if ":" in rest:
                    k, v = rest.split(":", 1)
                    current[k.strip()] = v.strip().strip('"').strip("'")
            elif current is not None and ":" in line:
                k, v = line.split(":", 1)
                current[k.strip()] = v.strip().strip('"').strip("'")
        if current is not None:
            waivers.append(current)
        return waivers


def validate_registry(waivers: list[dict[str, Any]], today: dt.date) -> tuple[list[str], list[dict[str, Any]]]:
    errors: list[str] = []
    valid: list[dict[str, Any]] = []
    for idx, entry in enumerate(waivers, start=1):
        if not isinstance(entry, dict):
            errors.append(f".ci-waivers.yml entry #{idx}: must be a mapping.")
            continue
        missing = [f for f in REQUIRED_FIELDS if not str(entry.get(f, "")).strip()]
        if missing:
            errors.append(f".ci-waivers.yml entry #{idx}: missing required fields: {', '.join(missing)}")
            continue

        wid = str(entry["id"]).strip()
        justification = str(entry["justification"]).strip()
        owner = str(entry["owner"]).strip()
        expires_raw = str(entry["expires"]).strip()

        if len(justification) < 15:
            errors.append(f"Waiver '{wid}': justification must be at least 15 characters.")
        if not owner.startswith("@"):
            errors.append(f"Waiver '{wid}': owner '{owner}' must start with '@'.")
        try:
            expires_date = dt.date.fromisoformat(expires_raw)
        except ValueError:
            errors.append(f"Waiver '{wid}': expires '{expires_raw}' must be YYYY-MM-DD.")
            continue
        if expires_date < today:
            errors.append(f"Waiver '{wid}': EXPIRED on {expires_raw} (today is {today.isoformat()}). Re-review or remove.")
            continue
        valid.append(entry)
    return errors, valid


def tracked_files(root: pathlib.Path) -> list[str]:
    res = subprocess.run(
        ["git", "-C", str(root), "ls-files"],
        capture_output=True,
        text=True,
        check=True,
    )
    return [line.strip() for line in res.stdout.splitlines() if line.strip()]


def matches_registry(rel: str, rule_id: str, valid_waivers: list[dict[str, Any]]) -> bool:
    for w in valid_waivers:
        wid = str(w["id"]).strip()
        scope = str(w["scope"]).strip()
        id_ok = wid == rule_id or wid in rule_id or rule_id in wid
        scope_ok = fnmatch.fnmatch(rel, scope) or rel == scope
        if id_ok and scope_ok:
            return True
    return False


def scan_inline_suppressions(
    root: pathlib.Path,
    valid_waivers: list[dict[str, Any]],
) -> tuple[list[str], int]:
    errors: list[str] = []
    count = 0
    for rel in tracked_files(root):
        if any(rel.startswith(p) or p in rel for p in SKIP_PATHS):
            continue
        if rel.lower().endswith(SELF_DOC_SUFFIXES):
            continue
        path = root / rel
        if not path.is_file():
            continue
        try:
            lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            continue
        for lineno, line in enumerate(lines, start=1):
            for kind, pat in INLINE_PATTERNS:
                m = pat.search(line)
                if not m:
                    continue
                count += 1
                rule_id = m.group(1).strip().lstrip("#").strip() or kind
                trailing = m.group(2).strip()
                has_inline_reason = (
                    (kind == "checkov" and ":" in trailing and len(trailing.lstrip(": ")) >= 10)
                    or (kind == "psscriptanalyzer" and "Justification" in trailing)
                    or ("waiver" in trailing.lower())
                    or ("--" in trailing and len(trailing.split("--", 1)[1].strip()) >= 10)
                )
                in_registry = matches_registry(rel, rule_id, valid_waivers)
                if not in_registry and not has_inline_reason:
                    errors.append(
                        f"{rel}:{lineno}: undocumented inline suppression ({kind}: {rule_id}). "
                        "Register it in .ci-waivers.yml with id, scope, justification, owner, and expires date."
                    )
                elif not in_registry:
                    # Even with inline reason, require expiry tracking in .ci-waivers.yml
                    errors.append(
                        f"{rel}:{lineno}: inline suppression ({kind}: {rule_id}) has no active entry in .ci-waivers.yml "
                        "(all suppressions require an expiry date and owner in .ci-waivers.yml)."
                    )
    return errors, count


def main() -> int:
    root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    today = dt.date.today()
    waiver_file = root / ".ci-waivers.yml"

    waivers: list[dict[str, Any]] = []
    errors: list[str] = []
    if waiver_file.exists():
        try:
            waivers = parse_waivers_yaml(waiver_file)
        except Exception as exc:
            errors.append(f"Failed to parse .ci-waivers.yml: {exc}")
    else:
        print("INFO: No .ci-waivers.yml found; expecting zero inline suppressions.")

    reg_errors, valid_waivers = validate_registry(waivers, today)
    errors.extend(reg_errors)

    inline_errors, inline_count = scan_inline_suppressions(root, valid_waivers)
    errors.extend(inline_errors)

    print(
        f"Waiver audit: {len(valid_waivers)} active waiver(s) in .ci-waivers.yml, "
        f"{inline_count} inline suppression(s) scanned."
    )
    if errors:
        print("Waiver audit FAILED:", file=sys.stderr)
        for err in errors:
            print(f"  ERROR: {err}", file=sys.stderr)
        return 1

    print("Waiver audit PASSED.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
