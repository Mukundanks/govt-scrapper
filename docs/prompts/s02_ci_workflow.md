# Prompt s02_ci_workflow: GitHub Actions CI (check script on Windows and Linux, gitleaks)

| Field | Value |
| --- | --- |
| Prompt ID | `s02_ci_workflow` |
| Sprint | 2, between the pipeline and web phases (project infrastructure) |
| Engineer | Engineer A (built the skeleton, the check script and the hooks) |
| Branch | `feature/s02_ci_workflow`, from `main` after the manager's records PR that adds this prompt is merged, in its own worktree |
| Status | Ready |
| Written by | Manager, 2026-12-08 |
| Decisions | Client, 2026-12-08: O-35 (Windows and Linux), O-36 (pinned gitleaks binary, SHA-256 checked, full history), O-37 (check script and gitleaks only), O-38 (required check after the first green run, O-39) |

## Before you run this (client only)

1. Merge the manager's records PR that adds this prompt, then update local `main`:

   ```powershell
   git -C D:\Study\open_source\scrapper pull --ff-only origin main
   ```

2. Create the worktree (PowerShell):

   ```powershell
   git -C D:\Study\open_source\scrapper worktree add -b feature/s02_ci_workflow D:\Study\open_source\scrapper_worktrees\s02_ci_workflow main
   ```

3. Open a new Claude Code session with that folder as its working folder and paste everything below the line.

## After the engineer's report (client only)

1. The manager reviews the branch, then gives the push and `gh pr create` commands (PR flow, O-26).
2. The PR itself is the real test: GitHub runs the new workflow on it. All three checks (`checks (windows-latest)`, `checks (ubuntu-latest)`, `gitleaks`) must be green before you merge.
3. After the merge, add those three checks as required status checks in the `protect-main` ruleset (O-39).

## Manager pre-flight (2026-12-08, not for the engineer)

Done on a scratch clone of `main` at `c36fce7` with exactly the file below: `uv sync --locked` succeeds; check script 4 of 4 PASS, 272 tests; `pre-commit run --all-files` all Passed (including `check yaml` on the new file); the file is stored as LF; it parses as YAML with jobs `checks` and `gitleaks`, `permissions: contents: read`, triggers `pull_request` and `push` on `main`; gitleaks 8.21.2 (the same release as the pre-commit hook) over the full history: no leaks. `git hash-object .github/workflows/ci.yml` = `9b89b4201c337f4a60250d1884499ba257ebfb9c`.

Pins, looked up with `gh api` on 2026-12-08: `actions/checkout` v7.0.1 = `3d3c42e5aac5ba805825da76410c181273ba90b1` (released 2026-07-20); `astral-sh/setup-uv` v10.3.3 = `68559e99cc807c1eb7e9238fd43a15bba460eec2` (2026-10-28; the newer v10.4.x releases were less than a week old, so not used); uv `0.13.13` (the local version); gitleaks 8.21.2 `linux_x64` SHA-256 `5bc41815076e6ed6ef8fbecc9d9b75bcae31f39029ceb55da08086315316e3ba`, from the release's own `checksums.txt`.

Limits: no Linux machine was available, so the tests have never run on Linux; the workflow itself can only be proven by the PR's own run. If the Linux job fails, the cause is logged as an Issue and fixed by its own prompt; this prompt's file does not change.

---

TASK: Add the GitHub Actions workflow `.github/workflows/ci.yml` exactly as given below, and nothing else.

BACKGROUND:
- The repository is public on GitHub, and changes reach `main` only through pull requests. There is no CI yet. The client wants the check script to run on every PR on Windows and Linux, and a secret scan of the whole git history.
- The gitleaks pre-commit hook scans only staged changes, so it cannot be reused in CI. The workflow downloads one fixed gitleaks release (the same version as the hook, 8.21.2) and checks its SHA-256 before running it.
- Security rules for the file: the job token is read-only (`permissions: contents: read`), every action is pinned by full commit hash, `persist-credentials: false`, no secrets, trigger `pull_request` (never `pull_request_target`).
- You cannot run the workflow yourself; GitHub runs it when the client opens the PR. Your checks are local.

DO EXACTLY THIS:

1. Check the starting state: `uv sync`, then `git status --short` prints nothing; `git branch --show-current` is `feature/s02_ci_workflow`; `git rev-parse HEAD` equals `git rev-parse main`, and `git rev-parse main` equals `git rev-parse origin/main`; `git ls-files docs/prompts/s02_ci_workflow.md` prints the path; `.github` does not exist; `uv run python scripts/check.py` shows 4 of 4 PASS and `272 passed`. If anything differs, stop and report.

2. Create the folder `.github/workflows/` and the file `.github/workflows/ci.yml` with exactly the text of the block below (LF line endings, one line break at the end, spaces only, no tabs, no other text). The block starts at the first `#` line and ends at the last `run:` line.

```yaml
# CI: runs on every pull request to main and on every push to main.
# - checks: the project's check script (ruff, ruff format, mypy, pytest) on Windows and Linux.
# - gitleaks: a secret scan of the whole git history.
#
# Security rules (see RESUME_HERE.md, O-35 to O-38):
# - The job token can only read the repository (permissions below).
# - Every action is pinned by its full commit hash; the comment names the release.
# - The gitleaks program is one fixed release, and its SHA-256 is checked before it runs.
# - No secrets are used, and the trigger is pull_request (never pull_request_target).

name: CI

on:
  pull_request:
    branches: [main]
  push:
    branches: [main]

permissions:
  contents: read

concurrency:
  group: ci-${{ github.ref }}
  cancel-in-progress: true

jobs:
  checks:
    name: checks (${{ matrix.os }})
    strategy:
      fail-fast: false
      matrix:
        os: [windows-latest, ubuntu-latest]
    runs-on: ${{ matrix.os }}
    timeout-minutes: 20
    steps:
      - name: Check out the code
        uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
        with:
          persist-credentials: false

      - name: Install uv
        uses: astral-sh/setup-uv@68559e99cc807c1eb7e9238fd43a15bba460eec2 # v10.3.3
        with:
          version: "0.13.13"
          enable-cache: false

      - name: Install Python and the locked dependencies
        run: uv sync --locked

      - name: Run the check script
        run: uv run python scripts/check.py

  gitleaks:
    name: gitleaks
    runs-on: ubuntu-latest
    timeout-minutes: 10
    env:
      GITLEAKS_VERSION: "8.21.2"
      GITLEAKS_SHA256: "5bc41815076e6ed6ef8fbecc9d9b75bcae31f39029ceb55da08086315316e3ba"
    steps:
      - name: Check out the code with its whole history
        uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
        with:
          fetch-depth: 0
          persist-credentials: false

      - name: Download gitleaks and check its SHA-256
        run: |
          cd "$RUNNER_TEMP"
          curl --silent --show-error --fail --location --output gitleaks.tar.gz \
            "https://github.com/gitleaks/gitleaks/releases/download/v${GITLEAKS_VERSION}/gitleaks_${GITLEAKS_VERSION}_linux_x64.tar.gz"
          echo "${GITLEAKS_SHA256}  gitleaks.tar.gz" | sha256sum --check --strict
          tar -xzf gitleaks.tar.gz gitleaks

      - name: Scan the whole git history for secrets
        run: $RUNNER_TEMP/gitleaks git --redact --no-banner --verbose .
```

   `git hash-object .github/workflows/ci.yml` must print `9b89b4201c337f4a60250d1884499ba257ebfb9c`. If it does not, compare your file with the block; do not change the block's content to make it match.

3. Run `uv sync --locked` (it must succeed and leave `uv.lock` unchanged), then `uv run python scripts/check.py` (4 of 4 PASS, `272 passed`).

4. Stage the file, run `uv run pre-commit run --all-files` (every hook Passed or Skipped; `check yaml` must be Passed), then commit from Git Bash with `git commit -F - <<'EOF'` ... `EOF`, using the exact message under COMMIT.

DO NOT:
- Do not change any file other than the new `.github/workflows/ci.yml`. Do not change `uv.lock`, `pyproject.toml`, `.pre-commit-config.yaml` or `scripts/check.py`.
- Do not change any pinned hash, version, checksum, permission, trigger or runner in the file, even to a newer release. Do not add jobs, steps, caches, secrets, badges or other workflow files.
- Do not push, add a remote, open a PR, merge, rebase, amend, or create other branches. Do not use `--no-verify`. If a commit goes wrong, stop and report.
- Do not download or run gitleaks or any other program yourself. Do not contact any live website.
- Do not add a `Co-Authored-By` line to the commit. Do not make decisions of your own; anything unclear is a question in the report.

VERIFY (paste each result in the report):
1. `uv run python scripts/check.py`: 4 of 4 PASS and `272 passed`.
2. `uv run pre-commit run --all-files`: every hook Passed or Skipped, `check yaml` Passed.
3. `git diff --stat main...HEAD`: exactly `.github/workflows/ci.yml`.
4. `git hash-object .github/workflows/ci.yml`: `9b89b4201c337f4a60250d1884499ba257ebfb9c`.
5. `git log --format='%h %s' main..HEAD`: one commit; `git log -1 --format=%B HEAD | head -c 3` prints `ci(`.
6. `git log -1 --format=%ae HEAD` ends with `users.noreply.github.com` (do not paste the address itself; just say yes or no).
7. `git ls-files --eol .github/workflows/ci.yml`: `i/lf`. `git status --short`: empty.

COMMIT (exact message):

```text
ci(s02_ci_workflow): run the check script and gitleaks on every pull request

The check script on Windows and Linux, and a gitleaks scan of the whole
history with a pinned release whose SHA-256 is checked. Read-only token,
actions pinned by commit hash.
```

REPORT (use exactly this format):
1. Starting state check: pass or fail, with details.
2. Changes per file.
3. VERIFY results 1 to 7.
4. Hooks that changed files, and which files.
5. Commit hash and branch.
6. Questions.
7. Noticed but not touched.
