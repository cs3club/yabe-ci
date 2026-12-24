# Onboarding a New Repository to `cs3club/yabe-ci`

Use this template to add CI/CD, security scanning, and automated PR grading to future `cs3club` repositories (such as `comp-hardening` or `The-CS3-Vault`) in under 10 minutes.

## Steps

1. Copy the template files into the target repository:
   - `ci.yml.template` -> `.github/workflows/ci.yml`
   - `security-scheduled.yml.template` -> `.github/workflows/security-scheduled.yml`
   - `.ci-waivers.yml.template` -> `.ci-waivers.yml`
   - `.github/CODEOWNERS` -> `.github/CODEOWNERS`
   - `.github/dependabot.yml` -> `.github/dependabot.yml`
   - `.github/pull_request_template.md` -> `.github/pull_request_template.md`
2. Replace `<YABE_CI_SHA>` in both workflow files with the current commit SHA of the latest `cs3club/yabe-ci` release tag (see `docs/UPGRADE_GUIDE.md`).
3. Toggle the optional jobs in `.github/workflows/ci.yml` based on repository contents:
   - Ansible repo? Enable `ansible` job (`run_molecule: true` if Docker Molecule scenarios exist).
   - PowerShell repo? Enable `powershell` job.
   - Uses SOPS + age? Set `require_sops: true`.
   - Markdown-only vault (e.g., `The-CS3-Vault`)? Keep `common-quality` + `security-sast` (`run_checkov: false`, `run_trivy: false`) + `pr-grader`.
4. Copy `configs/.yamllint.yml` and `configs/.pre-commit-config.yaml` (and `configs/.ansible-lint.yml` if Ansible) to the repo root.
5. Open a PR on a `ci` branch, confirm all checks pass green, and mark the status checks as **Required** in GitHub Branch Protection.
