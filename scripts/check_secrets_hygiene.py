#!/usr/bin/env python3
"""Verify secret-file and SOPS+age encryption hygiene across a repository.

Rules:
1. Fail if unencrypted secret files matching common filenames are tracked
   (e.g., secrets.yml, secrets.yaml, *.age private key files, *.key, *.pem, id_ed25519).
   Allowed exceptions: *.example, *.template, *.sample, and SOPS-encrypted *.sops.yml/yaml.
2. If require_sops=true (or if .sops.yaml / *.sops.yml exists):
   - Validate .sops.yaml exists and defines creation_rules with valid age1... recipients.
   - For every tracked *.sops.yml / *.sops.yaml outside *.example:
     verify it contains a top-level `sops:` metadata block and `ENC[` encrypted markers
     (or MAC) so plaintext secrets cannot be committed by mistake.
"""

from __future__ import annotations

import argparse
import pathlib
import re
import subprocess
import sys

ALLOWED_SUFFIXES = (".example", ".template", ".sample")

FORBIDDEN_FILENAMES = {
    "secrets.yml",
    "secrets.yaml",
    "vault_pass.txt",
    ".vault_pass",
    "id_rsa",
    "id_ed25519",
    "id_ecdsa",
    "keys.txt",
}

FORBIDDEN_SUFFIXES = (
    ".key",
    ".pem",
    ".pfx",
    ".p12",
    ".age",
    ".kdbx",
)

AGE_KEY_RE = re.compile(r"\bage1[0-9a-z]{58}\b")
AGE_PRIVATE_RE = re.compile(r"AGE-SECRET-KEY-1[0-9A-Z]+")


def tracked_files(root: pathlib.Path) -> list[str]:
    res = subprocess.run(
        ["git", "-C", str(root), "ls-files"],
        capture_output=True,
        text=True,
        check=True,
    )
    return [line.strip() for line in res.stdout.splitlines() if line.strip()]


def is_example(path: str) -> bool:
    lower = path.lower()
    return any(lower.endswith(suf) for suf in ALLOWED_SUFFIXES)


def is_sops_file(path: str) -> bool:
    name_lower = pathlib.PurePosixPath(path).name.lower()
    if name_lower in {".sops.yaml", ".sops.yml"}:
        return False
    lower = path.lower()
    return (".sops.yml" in lower or ".sops.yaml" in lower) and not is_example(lower)


def validate_sops_config(root: pathlib.Path, errors: list[str]) -> None:
    sops_cfg = root / ".sops.yaml"
    if not sops_cfg.exists():
        errors.append("Missing required .sops.yaml configuration file.")
        return

    content = sops_cfg.read_text(encoding="utf-8", errors="replace")
    if "creation_rules:" not in content:
        errors.append(".sops.yaml is missing top-level 'creation_rules:'.")
    if AGE_PRIVATE_RE.search(content):
        errors.append("CRITICAL: .sops.yaml appears to contain an AGE private key (AGE-SECRET-KEY-...)!")
    if not AGE_KEY_RE.search(content):
        errors.append(".sops.yaml does not list any valid age public key recipient (age1...).")


def validate_sops_file(root: pathlib.Path, rel: str, errors: list[str]) -> None:
    text = (root / rel).read_text(encoding="utf-8", errors="replace")
    if AGE_PRIVATE_RE.search(text):
        errors.append(f"CRITICAL: {rel} contains an AGE private key!")
    has_sops_block = bool(re.search(r"(?m)^sops:\s*$", text))
    has_enc_marker = "ENC[" in text
    has_mac = bool(re.search(r"(?m)^\s+mac:\s+ENC\[", text))
    if not (has_sops_block and has_enc_marker and has_mac):
        errors.append(
            f"{rel}: appears NOT to be SOPS-encrypted (missing 'sops:' metadata block, "
            "ENC[...] values, or 'mac: ENC[...]' signature). Encrypt with: "
            f"sops encrypt -i {rel}"
        )


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("root", nargs="?", default=".")
    parser.add_argument("--require-sops", action="store_true")
    args = parser.parse_args()

    root = pathlib.Path(args.root)
    files = tracked_files(root)
    errors: list[str] = []

    for rel in files:
        if is_example(rel):
            continue
        p = pathlib.PurePosixPath(rel)
        name_lower = p.name.lower()

        if name_lower in FORBIDDEN_FILENAMES:
            errors.append(
                f"{rel}: unencrypted secret/key filename must not be committed. "
                "Add to .gitignore and encrypt with SOPS+age or share out of band."
            )
        if name_lower.endswith(FORBIDDEN_SUFFIXES):
            errors.append(
                f"{rel}: private key/certificate/age key file must not be committed."
            )
        if is_sops_file(rel):
            validate_sops_file(root, rel, errors)

    has_sops = (root / ".sops.yaml").exists() or any(is_sops_file(f) for f in files)
    if args.require_sops or has_sops:
        validate_sops_config(root, errors)

    if errors:
        print("Secrets & SOPS hygiene check FAILED:", file=sys.stderr)
        for err in errors:
            print(f"  ERROR: {err}", file=sys.stderr)
        return 1

    print(
        f"Secrets & SOPS hygiene check PASSED ({len(files)} tracked files checked; "
        f"sops_validated={'yes' if (args.require_sops or has_sops) else 'n/a'})."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
