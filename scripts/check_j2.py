#!/usr/bin/env python3
"""Validate Jinja2 templates (.j2) for syntax errors and common footguns."""

from __future__ import annotations

import pathlib
import subprocess
import sys

IGNORED_PARTS = {".git", "_yabe_ci", ".venv", "venv", "node_modules", "__pycache__"}


def find_j2_files(root: pathlib.Path) -> list[pathlib.Path]:
    return sorted(
        p
        for p in root.rglob("*.j2")
        if not any(part in IGNORED_PARTS for part in p.parts)
    )


def check_with_jinja2(files: list[pathlib.Path]) -> list[str]:
    errors: list[str] = []
    try:
        from jinja2 import Environment, TemplateSyntaxError
    except ImportError:
        return ["jinja2 python package is not installed; install jinja2 before running check_j2.py"]

    env = Environment(autoescape=False)
    for path in files:
        text = path.read_text(encoding="utf-8", errors="replace")
        try:
            env.parse(text)
        except TemplateSyntaxError as exc:
            errors.append(f"{path}:{exc.lineno}: Jinja2 syntax error: {exc.message}")
    return errors


def check_with_j2lint(files: list[pathlib.Path]) -> list[str]:
    """Run j2lint if installed; return warnings/errors without crashing if absent."""
    try:
        res = subprocess.run(
            ["j2lint", "--json", *(str(f) for f in files)],
            capture_output=True,
            text=True,
            check=False,
        )
    except FileNotFoundError:
        print("INFO: j2lint not installed; ran Jinja2 AST parse check only.")
        return []

    if res.returncode != 0:
        out = (res.stdout + "\n" + res.stderr).strip()
        return [f"j2lint findings:\n{out}"]
    return []


def main() -> int:
    root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    files = find_j2_files(root)
    if not files:
        print("No .j2 templates found; skipping Jinja2 check.")
        return 0

    print(f"Checking {len(files)} Jinja2 template(s):")
    for f in files:
        print(f"  - {f}")

    errors = check_with_jinja2(files)
    errors.extend(check_with_j2lint(files))

    if errors:
        print("\nJinja2 validation FAILED:", file=sys.stderr)
        for err in errors:
            print(f"  ERROR: {err}", file=sys.stderr)
        return 1

    print("All Jinja2 templates passed validation.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
