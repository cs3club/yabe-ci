# `cs3club/yabe-ci` Architecture

## Why a Dedicated Public Reusable-Workflow Repository?

`cs3club` is a public GitHub **User account** rather than a GitHub Organization, so org-level `.github` defaults, org rulesets, and org secrets are unavailable. Hosting reusable workflows, shared configs, helper scripts, and governance docs in `cs3club/yabe-ci` gives every Yabe repository consistent enterprise-grade CI at **$0 cost** on public GitHub-hosted runners.

## Design Principles

1. **100% FOSS & $0 Cost:** No GHAS paid add-ons, no commercial action licenses (MIT `gitleaks` CLI binary verified by SHA-256), no AI API keys required in CI.
2. **Least Privilege:** Default `permissions: contents: read`. Narrow escalation to `security-events: write` or `pull-requests: write` only inside the single job that needs it.
3. **No Pwn-Request Exposure:** Workflows trigger on `pull_request` (never `pull_request_target` with PR checkout). Same-repo PRs get a sticky comment; fork PRs get the identical grading scorecard in `$GITHUB_STEP_SUMMARY`.
4. **Full SHA Pinning:** Every third-party action and `cs3club/yabe-ci` caller reference is pinned to a verified 40-character commit SHA.
5. **Hardened-by-Default with Auditable Waivers:** Lab-intentional settings (e.g., plaintext `vsftpd`, permissive range firewall rules) are documented in `.ci-waivers.yml` with owner and expiration date rather than disabling checks silently.

## Cost & Runner Usage Matrix

| Tool | License | Runs on | Notes |
| --- | --- | --- | --- |
| `yamllint`, `j2lint`, `jinja2` | GPL/MIT/BSD | `ubuntu-latest` | Free |
| `markdownlint-cli2` | MIT | `ubuntu-latest` | Free |
| `shellcheck` + `shfmt` | GPL/BSD | `ubuntu-latest` | Free (runs only if `.sh`/`.bash` exist) |
| `ansible-lint`, `ansible-core` | GPLv3 | `ubuntu-latest` | Free |
| `molecule` + Docker | MIT | `ubuntu-latest` | Free (Docker pre-installed on GitHub runners) |
| `pwsh`, `PSScriptAnalyzer`, `Pester` | MIT | `ubuntu-latest` | Free (no Windows runner minutes burned!) |
| `checkov`, `trivy`, `semgrep` OSS | Apache/LGPL | `ubuntu-latest` | Free OSS rulesets |
| `gitleaks` CLI v8.30.1 | MIT | `ubuntu-latest` | Free (checksum-verified binary; avoids org EULA) |
| `actionlint`, `zizmor`, `osv-scanner` | MIT/Apache | `ubuntu-latest` | Free |
| CodeQL (`actions` only) | GitHub free tier | `ubuntu-latest` | Free on public repos |
| OpenSSF Scorecard | Apache-2.0 | `ubuntu-latest` | Free on public repos (push/schedule) |
