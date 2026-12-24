# Vetted `skills.sh` & Agent Skill Sources

> **Design-time only.** These pure-markdown skill specifications were inspected during pipeline design to distill senior reviewer checklists into deterministic CI rules, `REVIEWER_RUBRIC.md`, and PR templates. **No third-party agent skills, installer scripts, or bundled `node_modules` were installed or executed**, and no AI API keys are required in CI.

## Supply-Chain Safety Criteria

Following public security advisories around deceptive leaderboard packages (e.g., *LeaderboardCoup* / `ClawHavoc` campaigns distributing malicious `-kit` repositories via registry rankings):

1. Only pure-markdown documentation/checklists (`SKILL.md` / `.md`) from established, identifiable engineering/security organizations were inspected.
2. Packages with bundled install scripts, compiled binaries, or `node_modules/` were **rejected**.
3. `npx skills add` was **not** run blindly against trending leaderboards.
4. All upstream files were read read-only from canonical GitHub repositories.

## Sources Inspected

| Source | Publisher | File Inspected | Criteria Adopted | Criteria Rejected / Adapted |
| --- | --- | --- | --- | --- |
| [`obra/superpowers`](https://github.com/obra/superpowers) | Jesse Vincent / Obra (widely audited OSS) | `skills/requesting-code-review/SKILL.md`, `code-reviewer.md` | Severity tiers (**Critical / Important / Minor**); diff-scoped review context; explicit **"Declined to judge"** / waiver transparency; actionable `file:line` + why + how-to-fix format; test & backwards-compat checklist. | Subagent dispatch workflow (replaced by deterministic GitHub Actions jobs + human review). |
| [`anthropics/claude-code-security-review`](https://github.com/anthropics/claude-code-security-review) | Anthropic (official) | `.claude/commands/security-review.md` | High-confidence (>80%) exploitation focus to minimize noisy false positives; emphasis on command injection, template injection, input validation, and privilege escalation in PR diffs. | LLM-based scanning (replaced by deterministic OSS scanners: Semgrep, Checkov, Trivy, Gitleaks, PSScriptAnalyzer). Exclusion of secret-on-disk scanning was **rejected** — we actively enforce Gitleaks + SOPS+age hygiene. |
| [`getsentry/skills`](https://github.com/getsentry/skills) | Sentry (official) | `skills/gha-security-review/SKILL.md`, `skills/code-review/SKILL.md` | Threat model for GitHub Actions (`pull_request_target` pwn requests, expression injection via `${{ }}` in `run:`, credential persistence, SHA pinning); runtime/side-effects/backwards-compat/test coverage checklist. | Django/ORM-specific items (not applicable to Ansible/PowerShell IaC repos). |
| [`trailofbits/skills`](https://github.com/trailofbits/skills) | Trail of Bits (official security firm) | `plugins/sharp-edges/skills/sharp-edges/SKILL.md` | **"Pit of success" / hardened-by-default** design philosophy: insecure configurations (e.g. disabled SSH host-key checking, `no_root_squash`, unquoted shell secrets, `0777` modes) should fail loudly by default unless explicitly waived. | API/cryptographic-library ergonomics items outside IaC scope. |

## Random / Unvetted Packages Rejected

- Unverified `-kit` repositories and anonymous trending entries on `skills.sh` leaderboards (rejected due to *LeaderboardCoup* supply-chain risk).
- Any skill bundling executable setup scripts, telemetry hooks, or binary blobs.

## Mapping to Deterministic CI Controls

| Review Criterion | Automated Control in `yabe-ci` |
| --- | --- |
| Command & template injection | `configs/semgrep-rules.yml`, `ansible-lint`, `check_j2.py` |
| Secret & key exposure | `gitleaks` v8.30.1 (checksum-verified MIT binary) + `check_secrets_hygiene.py` |
| Hardened defaults & footguns | `checkov`, `trivy config`, `PSScriptAnalyzerSettings.psd1`, `configs/.ansible-lint.yml` |
| GitHub Actions supply-chain safety | Full 40-char SHA pinning, `persist-credentials: false`, `env:` indirection, `actionlint`, `zizmor`, CodeQL (`actions`), OpenSSF Scorecard |
| Explicit, auditable exceptions | `check_waivers.py` + `.ci-waivers.yml` + `.github/CODEOWNERS` |
| Actionable student feedback | `reusable-pr-grader.yml` sticky scorecard + `REVIEWER_RUBRIC.md` |
