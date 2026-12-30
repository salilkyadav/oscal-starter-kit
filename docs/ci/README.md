# Enabling GitHub Actions CI

This repository includes a ready-to-use GitHub Actions workflow in [`validate.yml`](./validate.yml) that validates every OSCAL example, template, and resolved profile on every push and pull request.

It is stored under `docs/ci/` so you can enable it explicitly with a token or UI session that has the `workflow` scope.

## How to Enable

1. Copy the workflow file into `.github/workflows/`:
   ```bash
   mkdir -p .github/workflows
   cp docs/ci/validate.yml .github/workflows/validate.yml
   ```
2. Commit and push to `main` (or create `.github/workflows/validate.yml` directly in the GitHub web UI).
