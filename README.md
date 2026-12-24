# `cs3club/yabe-ci`

Shared, 100% FOSS reusable GitHub Actions workflows, security configurations, grading scorecard scripts, and review standards for the **Robert Morris University Cyber Security Student Success Club (`cs3club`)** Yabe cyber range repositories.

## Reusable Workflows

| Workflow | Purpose |
| --- | --- |
| `.github/workflows/reusable-common-quality.yml` | `yamllint`, `markdownlint`, `shellcheck`/`shfmt`, `j2lint` + Jinja2 syntax, Conventional PR title, `CODEOWNERS`, waiver audit |
| `.github/workflows/reusable-ansible-ci.yml` | `ansible-lint` (`production`), `ansible-playbook --syntax-check`, `requirements.yml` check, optional Molecule Docker tests |
| `.github/workflows/reusable-powershell-ci.yml` | `PSScriptAnalyzer` (strict), PowerShell parser check, Pester mocked unit tests (`pwsh` on Linux runners) |
| `.github/workflows/reusable-security-sast.yml` | Checkov, Trivy (`config` + `fs`), Semgrep OSS, OSV-Scanner, Gitleaks (MIT CLI), secret/SOPS hygiene, `actionlint`, `zizmor`, CodeQL (`actions`), OpenSSF Scorecard, SARIF upload |
| `.github/workflows/reusable-pr-grader.yml` | Single sticky PR grading scorecard comment (+ `$GITHUB_STEP_SUMMARY` for fork PRs) |

## Documentation & Governance

- [REVIEWER_RUBRIC.md](REVIEWER_RUBRIC.md) — Student-friendly grading & review rubric
- [WAIVER_PROCESS.md](WAIVER_PROCESS.md) — Formal, expiring waiver policy for intentional lab behaviors
- [docs/SKILL_SOURCES.md](docs/SKILL_SOURCES.md) — Vetted pure-markdown skill sources & supply-chain notes
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) — Threat model, cost breakdown, and runner matrix
- [docs/UPGRADE_GUIDE.md](docs/UPGRADE_GUIDE.md) — How to tag releases and bump SHAs in caller repos
- [templates/onboarding/README.md](templates/onboarding/README.md) — Onboard future repos (`comp-hardening`, `The-CS3-Vault`, etc.)
- [CONTRIBUTING.md](CONTRIBUTING.md) & [SECURITY.md](SECURITY.md)

## Quick Start for Students (Run Locally)

```bash
pip install pre-commit yamllint jinja2 j2lint ansible-core ansible-lint
pre-commit install
pre-commit run --all-files
```
