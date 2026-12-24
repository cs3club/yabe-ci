#!/usr/bin/env python3
"""Validate Ansible requirements.yml structure and collection naming/version constraints."""

from __future__ import annotations

import pathlib
import re
import sys

FQCN_COLLECTION_RE = re.compile(r"^[a-z0-9_]+\.[a-z0-9_]+$")
VERSION_CONSTRAINT_RE = re.compile(r"^(>=|<=|>|<|==|~=|!=)?\d+\.\d+(\.\d+)?(-[a-zA-Z0-9.]+)?$")


def main() -> int:
    root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    req_file = root / "requirements.yml"
    if not req_file.exists():
        print("No requirements.yml found; skipping requirements check.")
        return 0

    try:
        import yaml
    except ImportError:
        print("ERROR: PyYAML not installed.", file=sys.stderr)
        return 1

    data = yaml.safe_load(req_file.read_text(encoding="utf-8"))
    errors: list[str] = []
    warnings: list[str] = []

    if not isinstance(data, dict):
        print("ERROR: requirements.yml must be a YAML mapping.", file=sys.stderr)
        return 1

    collections = data.get("collections")
    if collections is not None:
        if not isinstance(collections, list):
            errors.append("'collections:' must be a list.")
        else:
            seen: set[str] = set()
            for idx, entry in enumerate(collections, start=1):
                if isinstance(entry, str):
                    name = entry
                    version = None
                elif isinstance(entry, dict):
                    name = str(entry.get("name", "")).strip()
                    version = entry.get("version")
                else:
                    errors.append(f"collections[{idx}]: invalid entry type.")
                    continue

                if not FQCN_COLLECTION_RE.match(name):
                    errors.append(f"collections[{idx}]: invalid collection name '{name}'.")
                if name in seen:
                    errors.append(f"Duplicate collection entry: '{name}'.")
                seen.add(name)

                if version is None or str(version).strip() == "":
                    warnings.append(
                        f"Collection '{name}' has no version constraint; consider pinning (e.g. version: \">=1.0.0\" or exact \"1.2.3\")."
                    )
                else:
                    vstr = str(version).strip()
                    if vstr == "*" or not VERSION_CONSTRAINT_RE.match(vstr):
                        errors.append(
                            f"Collection '{name}' has invalid/unbounded version constraint '{vstr}'."
                        )

    for w in warnings:
        print(f"WARNING: {w}")
    if errors:
        for e in errors:
            print(f"ERROR: {e}", file=sys.stderr)
        return 1

    print(f"requirements.yml validation PASSED ({len(collections or [])} collection(s), {len(warnings)} warning(s)).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
