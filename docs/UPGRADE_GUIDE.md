# Upgrading `cs3club/yabe-ci` in Caller Repositories

All caller repositories (`yabe-linux`, `yabe-windows`, `yabe-firewall`, and future onboarded repos) pin `cs3club/yabe-ci` reusable workflows to a **full 40-character commit SHA** with a trailing semantic version comment:

```yaml
uses: cs3club/yabe-ci/.github/workflows/reusable-common-quality.yml@<40-char-sha> # v1.0.0
```

## Release Steps (Maintainers)

1. Merge changes into `cs3club/yabe-ci` `main` via PR (ensure `yabe-ci`'s own CI passes green).
2. Create an annotated semantic version tag:

   ```bash
   git checkout main && git pull
   git tag -a v1.1.0 -m "Release v1.1.0: summary of changes"
   git push origin v1.1.0
   ```

3. Obtain the full 40-char commit SHA for the tag:

   ```bash
   git rev-list -n 1 v1.1.0
   ```

## Updating Caller Repositories

1. Dependabot PRs automatically propose SHA bumps for `github-actions` references in `.github/workflows/`.
2. Or update manually by replacing both:
   - the `@<sha>` in each `uses: cs3club/yabe-ci/.github/workflows/...` line, AND
   - the `yabe_ci_ref: "<sha>"` input passed to each reusable workflow.
3. Verify the PR grading scorecard passes green before merging.
