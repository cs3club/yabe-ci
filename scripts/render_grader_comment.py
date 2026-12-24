#!/usr/bin/env python3
"""Render the student-friendly PR grading scorecard markdown comment."""

from __future__ import annotations

import argparse
import os
import pathlib


ICON = {
    "success": "✅ Pass",
    "failure": "❌ Fail",
    "skipped": "⏭️ Skipped",
    "cancelled": "🚫 Cancelled",
}


def fmt(status: str) -> str:
    return ICON.get(status.lower(), f"⚠️ {status or 'Unknown'}")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required=True)
    parser.add_argument("--repo", default=os.environ.get("GITHUB_REPOSITORY", ""))
    parser.add_argument("--common-status", default="skipped")
    parser.add_argument("--pr-hygiene-status", default="skipped")
    parser.add_argument("--ansible-status", default="skipped")
    parser.add_argument("--molecule-status", default="skipped")
    parser.add_argument("--powershell-status", default="skipped")
    parser.add_argument("--sast-status", default="skipped")
    parser.add_argument("--secrets-status", default="skipped")
    parser.add_argument("--workflow-sec-status", default="skipped")
    parser.add_argument("--waivers-status", default="skipped")
    parser.add_argument("--waiver-count", default="0")
    args = parser.parse_args()

    statuses = [
        args.common_status,
        args.pr_hygiene_status,
        args.ansible_status,
        args.molecule_status,
        args.powershell_status,
        args.sast_status,
        args.secrets_status,
        args.workflow_sec_status,
        args.waivers_status,
    ]
    has_failure = any(s.lower() in {"failure", "cancelled"} for s in statuses)
    overall = (
        "🔴 **Changes Required — Fix failing checks before requesting maintainer review**"
        if has_failure
        else "🟢 **All Required Checks Passed — Ready for `@server2090` / `@csquinn` review**"
    )

    body = f"""## 🛡️ Yabe Range Automated Grading Scorecard

{overall}

| Category | Check | Status | Local Remediation |
| --- | --- | --- | --- |
| **Lint & Quality** | YAML, Markdown, Shell, Jinja2 | {fmt(args.common_status)} | `pre-commit run --all-files` |
| **Docs & PR Hygiene** | Conventional PR title & CODEOWNERS | {fmt(args.pr_hygiene_status)} | Rename PR: `feat(role): short summary` |
| **Ansible Quality** | `ansible-lint`, syntax check, `requirements.yml` | {fmt(args.ansible_status)} | `ansible-lint && ansible-playbook site.yml --syntax-check` |
| **Dynamic Tests** | Molecule converge/idempotence/verify | {fmt(args.molecule_status)} | `molecule test` |
| **PowerShell** | `PSScriptAnalyzer` + Pester unit tests | {fmt(args.powershell_status)} | `pwsh -c "Invoke-ScriptAnalyzer -Path . -Recurse"` |
| **Security / SAST** | Checkov, Trivy config/fs, Semgrep OSS, OSV | {fmt(args.sast_status)} | See Security tab / job log for rule ID & line |
| **Secrets & SOPS** | Gitleaks + `.sops.yaml` / encryption check | {fmt(args.secrets_status)} | Never commit plaintext secrets; use `sops encrypt -i` |
| **Workflow Security** | `actionlint`, `zizmor`, CodeQL (actions) | {fmt(args.workflow_sec_status)} | Pin all Actions to full 40-char SHAs |
| **Waiver Audit** | `.ci-waivers.yml` justification & expiry | {fmt(args.waivers_status)} ({args.waiver_count} active) | Update `.ci-waivers.yml` (CODEOWNERS approval required) |

### Quick Next Steps for Students
1. Click any **❌ Fail** check above to see the exact file, line number, and rule ID.
2. Run checks locally before pushing:
   ```bash
   pip install pre-commit
   pre-commit run --all-files
   ```
3. Need a justified exception for an intentional Yabe lab behavior (e.g., plaintext `vsftpd` or RFC1918 lab rules)?
   Follow [`WAIVER_PROCESS.md`](https://github.com/cs3club/yabe-ci/blob/main/WAIVER_PROCESS.md) — every waiver requires a rule ID, exact scope, technical justification, owner, and expiry date, and requires `@server2090` or `@csquinn` approval.
4. Review the grading criteria in [`REVIEWER_RUBRIC.md`](https://github.com/cs3club/yabe-ci/blob/main/REVIEWER_RUBRIC.md).

<!-- yabe-ci-grader -->
*Repository: `{args.repo}` • Powered by 100% FOSS tooling in [`cs3club/yabe-ci`](https://github.com/cs3club/yabe-ci)*
"""
    pathlib.Path(args.output).write_text(body, encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
