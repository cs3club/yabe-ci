# Yabe Cyber Range Reviewer Rubric

This rubric guides both automated CI grading and human review by `@server2090` and `@csquinn` across all Yabe repositories (`yabe-linux`, `yabe-windows`, `yabe-firewall`).

Severity levels follow the review model distilled in [docs/SKILL_SOURCES.md](docs/SKILL_SOURCES.md):

- **Critical (Blocking):** Security vulnerability, secret leak, broken syntax, or unwaived policy violation. Must be fixed before merge.
- **Important (Should Fix):** Idempotency gap, missing error handling, unquoted variables, missing test assertions, or incomplete docs.
- **Minor (Nice to Have):** Style polish, naming consistency, or optional refactor.

---

## 1. Lint & Code Quality

- [ ] YAML passes `yamllint` with no syntax errors or implicit octal values (`mode: '0644'`, quoted).
- [ ] Markdown passes `markdownlint`.
- [ ] Shell scripts (if any) pass `shellcheck` and `shfmt`.
- [ ] Jinja2 templates (`.j2`) parse cleanly with no syntax errors and pass `j2lint`.
- [ ] PR title follows Conventional Commits (`feat(fs01): ...`, `fix(dc01): ...`, `docs: ...`, `security: ...`).
- [ ] `.github/CODEOWNERS` remains intact (`* @server2090 @csquinn`).

## 2. Ansible & IaC Quality

- [ ] Every task has a clear, human-readable `name:` using FQCN modules (e.g., `ansible.builtin.import_tasks`, not bare `import_tasks`).
- [ ] Playbook passes `ansible-lint` (`production` profile) and `ansible-playbook site.yml --syntax-check`.
- [ ] `requirements.yml` uses valid collection FQCNs and version constraints (exact pinning recommended for reproducibility, as in `yabe-firewall`).
- [ ] **Idempotence:** Re-running a role/playbook makes **0 changes** on the second converge.
- [ ] `shell`/`command` tasks are used only when no native Ansible module exists, include `changed_when:` / `failed_when:`, and quote interpolated variables with `| quote` (or pass secrets via `stdin:`).
- [ ] Role variables live in `vars/main.yml` or `inventory/group_vars/`, never hardcoded secrets in tasks.

## 3. PowerShell Quality (`yabe-windows`)

- [ ] Scripts parse cleanly under `pwsh` (`[System.Management.Automation.Language.Parser]`).
- [ ] Scripts pass `PSScriptAnalyzer` under strict rules (`Error` and `Warning` severity fail CI).
- [ ] Mutating scripts declare `[CmdletBinding(SupportsShouldProcess)]` and honor `--check` (`-WhatIf`).
- [ ] No `Invoke-Expression`, empty `catch {}` blocks, plaintext password parameters, or disabled TLS certificate checks.
- [ ] Pester unit tests exist under `tests/` mocking external AD/GPO cmdlets to verify idempotency and change reporting.

## 4. Security, Secrets & Supply Chain

- [ ] Zero hardcoded passwords, tokens, private keys, or `AGE-SECRET-KEY-` values in the diff or git history (`gitleaks`).
- [ ] No unencrypted secret files committed (`vars/secrets.yml`, `*.key`, `*.pem`, `*.age`).
- [ ] Repositories using SOPS + age have a valid `.sops.yaml` listing only public `age1...` keys, and every `*.sops.yml` outside `*.example` has a valid `sops:` metadata block + `ENC[...]` values.
- [ ] File modes follow least privilege (never `0777` or `0666`).
- [ ] SSH `host_key_checking` stays `True`; NFS exports never enable `no_root_squash` without an approved waiver.
- [ ] Checkov, Trivy (`config` + `fs`), Semgrep OSS, and OSV-Scanner report zero unwaived HIGH/CRITICAL findings.
- [ ] All GitHub Actions are pinned to full 40-character commit SHAs with least-privilege `permissions:` and `persist-credentials: false`.

## 5. Dynamic Testing

- [ ] **`yabe-linux`:** Molecule scenario converges cleanly, reports 0 changes on idempotence pass, and passes `verify.yml` assertions.
- [ ] **`yabe-windows`:** Pester mocked unit tests pass on `pwsh` + `ansible-playbook --syntax-check` succeeds with installed collections.
- [ ] **`yabe-firewall`:** `ansible-playbook --syntax-check` succeeds with pinned `pfsensible.core` and collections, plus task assertion validation passes.

## 6. Waivers & Intentional Lab Behavior

- [ ] Any intentional range weakness (e.g., plaintext `vsftpd`, permissive baseline firewall rules prior to hardening week, HTTP WinRM inside isolated lab) is recorded in `.ci-waivers.yml` with `id`, `scope`, `justification` (>= 15 chars), `owner`, and future `expires` date (`YYYY-MM-DD`).
- [ ] No silent global rule disables.
- [ ] Waiver changes are reviewed and approved by `@server2090` or `@csquinn`.

## 7. Review Sign-Off Checklist (Maintainers)

- [ ] Automated PR grading scorecard is green.
- [ ] Scope of diff matches PR description and active range architecture.
- [ ] Backwards compatibility considered for sibling/upcoming student branches.
- [ ] Verdict: **Approve** / **Request Changes** (referencing file:line + concrete fix).
