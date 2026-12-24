# Contributing to `cs3club/yabe-ci`

Thank you for helping improve CI, security checks, and student feedback for the Robert Morris University Cyber Security Student Success Club (`cs3club`) Yabe cyber range.

## Workflow

1. Fork or branch from `main` using a descriptive branch name (e.g., `feat/add-vyos-checks`).
2. Follow Conventional Commits in PR titles: `feat:`, `fix:`, `docs:`, `ci:`, `security:`, `chore:`.
3. Pin any new or updated GitHub Action to a **full 40-character commit SHA** with a trailing version comment.
4. Keep permissions least-privilege (`contents: read` default) and `persist-credentials: false` on every checkout.
5. Run local checks before opening a PR:

   ```bash
   pip install pre-commit
   pre-commit run --all-files
   ```

6. Changes require review by `@server2090` or `@csquinn`.
