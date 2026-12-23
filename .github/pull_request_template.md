## Summary

<!-- What does this PR change and why? -->

## Type of Change

- [ ] `feat` — New role, service, rule, or capability
- [ ] `fix` — Bug fix or idempotency fix
- [ ] `security` — Hardening, SOPS/encryption, or CI security improvement
- [ ] `docs` — Documentation only
- [ ] `ci` — Workflow or tooling update
- [ ] `refactor` / `chore`

## Pre-Review Checklist

- [ ] PR title follows Conventional Commits (`feat(role): short summary`)
- [ ] No plaintext secrets, private keys, or `AGE-SECRET-KEY-` values included
- [ ] Ran checks locally (`pre-commit run --all-files` / `ansible-lint` / `pwsh` Pester as applicable)
- [ ] Any intentional lab exception is recorded in `.ci-waivers.yml` with justification and expiry date
- [ ] Automated PR grading scorecard is green before requesting `@server2090` / `@csquinn` review

## Testing Notes

<!-- How did you test this? (syntax check, Molecule, Pester, lab VM run, etc.) -->
