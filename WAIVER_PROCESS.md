# Auditable CI Waiver Process

The Yabe cyber range intentionally includes certain baseline or vulnerable configurations (for example, plaintext `vsftpd` prior to TLS hardening week, or permissive initial pfSense rules on isolated lab VLANs).

To keep CI **hardened-by-default** without silently disabling security rules globally, every exception must use a **formal, time-bounded, auditable waiver**.

## Rules

1. **No silent global disables.** Do not add broad `skip_list` entries in `.ansible-lint` or disable entire scanner categories.
2. **Every waiver requires 5 fields** in `.ci-waivers.yml`:
   - `id`: Exact rule ID (e.g., `CKV_ANSIBLE_1`, `risky-shell-pipe`, `yabe-ansible-nfs-no-root-squash`)
   - `scope`: Exact file path or tight glob (e.g., `roles/fs01/tasks/vsftpd_infrastructure.yml`)
   - `justification`: At least 15 characters explaining **why** this is required for the Yabe range
   - `owner`: Maintainer or student GitHub handle starting with `@`
   - `expires`: ISO date (`YYYY-MM-DD`) when the waiver must be re-reviewed or removed (CI fails once expired!)
3. **Inline suppressions must also be registered.** If you add `# checkov:skip=...`, `# nosemgrep: ...`, `# noqa: ...`, `# yamllint disable`, or `[SuppressMessageAttribute(...)]`, you **must** also have a matching non-expired entry in `.ci-waivers.yml`.
4. **CODEOWNERS approval required.** `.ci-waivers.yml` is protected by `.github/CODEOWNERS` (`* @server2090 @csquinn`), so students cannot self-approve new waivers.

## Example `.ci-waivers.yml`

```yaml
---
waivers:
  - id: yabe-lab-plaintext-vsftpd
    scope: roles/fs01/templates/vsftpd.conf.j2
    justification: Intentional plaintext FTP baseline on isolated Yabe lab VLAN before CA/FTPS hardening phase.
    owner: "@server2090"
    expires: "2027-05-15"
```

## Expiration & Renewal

When a waiver expires, `scripts/check_waivers.py` fails CI on the next PR or scheduled scan. Maintainers must either:

- **Fix the underlying issue** and remove the waiver, OR
- **Renew the waiver** with an updated `expires` date and refreshed justification confirming the lab exception is still necessary.
