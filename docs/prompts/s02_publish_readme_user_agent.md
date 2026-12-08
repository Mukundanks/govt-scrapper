# Prompt s02_publish_readme_user_agent: repo link in the User-Agent, and an up-to-date README

| Field | Value |
| --- | --- |
| Prompt ID | `s02_publish_readme_user_agent` |
| Engineer | Engineer A (owner of `config`, `fetching` and the skeleton README), fresh session |
| Branch | `feature/s02_publish_readme_user_agent`, from `main`, in its own worktree |
| Status | Ready (client asked 2026-12-08, after the acceptance summary) |
| Written by | Manager, 2026-12-08 |
| Spec | `docs/REQUIREMENTS.md` v1.0, section 6 (User-Agent); `docs/ACCEPTANCE_SUMMARY.md`, gaps 1 and 2 |

## Before you run this (client only)

1. Make sure the manager's PR that adds this prompt is merged, then run in PowerShell, one at a time:

   ```powershell
   git -C D:\Study\open_source\scrapper switch main
   ```

   ```powershell
   git -C D:\Study\open_source\scrapper pull --ff-only origin main
   ```

   ```powershell
   git -C D:\Study\open_source\scrapper ls-files --error-unmatch docs/prompts/s02_publish_readme_user_agent.md
   ```

   The last one prints the path.
2. Create the worktree (a separate folder beside the project, as for every engineer prompt, so this session cannot touch your main folder):

   ```powershell
   git -C D:\Study\open_source\scrapper worktree add -b feature/s02_publish_readme_user_agent D:\Study\open_source\scrapper_worktrees\s02_publish_readme_user_agent main
   ```

3. Open a new Claude Code session with `D:\Study\open_source\scrapper_worktrees\s02_publish_readme_user_agent` as its working folder, and paste everything below the line.

## Manager pre-flight (2026-12-08, not for the engineer)

On a throw-away clone of `main` (`2d06ff3`): with only the test block applied, `tests/test_http_client.py` gives `1 failed, 24 passed`; with every block applied, 326 tests, 4 of 4 PASS, every pre-commit hook Passed or Skipped, LF endings. Python's `urllib.robotparser` still matches the new User-Agent to `User-agent: *` (allowed list page, refused `/user/login`). This prompt was built from the trial blocks by script and replayed on a fresh clone: every block applies once and the three files hash to the values in VERIFY.

---

TASK: Add the public repo link to the User-Agent, and bring the README's Status and usage sections up to date, exactly as given below, and nothing else.

BACKGROUND:
- Spec section 6: the User-Agent is `lsg-scraper/0.1`, and "a repo link is added once the project is published (`lsg-scraper/0.1 (+<repo URL>)`)". The repo is public at `https://github.com/Mukundanks/govt-scrapper`. The value lives in `sites/lsgkerala_websites.toml`, and one test checks the header sent.
- The README still says "Sprint 0 skeleton. Not working yet." and "Planned use (from Sprint 2)", and does not show the `recheck` command. The MVP is finished and the commands work.
- All changes are given below, byte for byte; your job is to apply them in order, show the test failing first, and check everything.
- No network access, ever. Do not run `lsg-scraper run` or `recheck`, and do not start the UI.

DO EXACTLY THIS:

**Step 1. Check the starting state.** You are in `D:\Study\open_source\scrapper_worktrees\s02_publish_readme_user_agent`. Run `uv sync` first. Then stop and report, changing nothing, if any item differs:
- `git branch --show-current` prints `feature/s02_publish_readme_user_agent`.
- `git status --short` prints nothing.
- `git rev-parse HEAD` and `git rev-parse main` print the same hash.
- `git ls-files docs/prompts/s02_publish_readme_user_agent.md` prints the path.
- `uv run python scripts/check.py` shows 4 of 4 PASS and `326 passed`.

**Step 2. Test first.** Apply this replacement. The "Replace" text occurs exactly once in the file; if it does not, stop and report. Copy the blocks exactly, including indentation; keep LF line endings.

tests/test_http_client.py, replacement 1. Replace:

```python
    assert request.headers["User-Agent"] == "lsg-scraper/0.1"
```

with:

```python
    assert (
        request.headers["User-Agent"]
        == "lsg-scraper/0.1 (+https://github.com/Mukundanks/govt-scrapper)"
    )
```

Then run `uv run pytest -q tests/test_http_client.py`. It must show `1 failed, 24 passed` (the header is still the old one). Paste the summary line in the report.

**Step 3. Change the settings and the README.** Apply these replacements, in this order, the same way:

sites/lsgkerala_websites.toml, replacement 1. Replace:

```toml
user_agent = "lsg-scraper/0.1"
```

with:

```toml
user_agent = "lsg-scraper/0.1 (+https://github.com/Mukundanks/govt-scrapper)"
```

README.md, replacement 1. Replace:

```markdown
## Status

Sprint 0 skeleton. Not working yet.
```

with:

```markdown
## Status

Working. The MVP (Sprint 2) was finished on 2026-12-08: the first site's
data is in `output/`.
```

README.md, replacement 2. Replace:

````markdown
## Planned use (from Sprint 2)

Start the local web UI, then press **Start**:

```powershell
uv run lsg-scraper ui
```

Or run from the command line:

```powershell
uv run lsg-scraper run lsgkerala_websites
```
````

with:

````markdown
## Use

Start the local web UI, open <http://127.0.0.1:5000/> in a browser, then
press **Start**:

```powershell
uv run lsg-scraper ui
```

The UI listens on this computer only. Use `--port` to choose another port.

Or run from the command line:

```powershell
uv run lsg-scraper run lsgkerala_websites
```

To check a saved run again without downloading (for example after a fix),
give the folder of its saved pages:

```powershell
uv run lsg-scraper recheck lsgkerala_websites cache/lsgkerala_websites/<run timestamp>
```
````

**Step 4. Check and commit.**
- `uv run python scripts/check.py` must show 4 of 4 PASS and `326 passed`.
- `git add -A`, then check LF line endings (`git ls-files --eol` shows `i/lf` for the three files), then `uv run pre-commit run --all-files`; every hook must be Passed or Skipped. If a hook changes a file, stop and report.
- Commit from the **Bash tool (Git Bash), not PowerShell** (M-004), in the terminal so the hooks run: `git commit -F - <<'EOF'`, then the exact message from COMMIT, then `EOF`.

DO NOT:
- Do not change any file other than the three named above: `sites/lsgkerala_websites.toml`, `tests/test_http_client.py`, `README.md`. Do not touch `docs/` (the manager keeps those records), `src/`, `output/` or `cache/`. Leave `tests/test_robots.py` as it is: it uses its own constant.
- Do not change the given blocks, and do not add your own tests or improvements. Anything else you notice goes under "Noticed but not touched".
- Do not add dependencies or change `pyproject.toml` or `uv.lock`. `uv sync` must not change `uv.lock`; if it does, stop and report.
- Do not loosen, disable or add ignore rules to ruff, mypy, pytest or pre-commit. No `# type: ignore` and no `# noqa`.
- Do not use `--no-verify`. Do not push, add a remote, merge, rebase, amend, delete branches, or create any other branch or worktree. If a commit goes wrong, stop and report instead of amending.
- Do not contact `lsgkerala.gov.in`, GitHub or any live website, do not run `lsg-scraper run` or `lsg-scraper recheck`, and do not start the UI.
- Do not write the client's email into any file or report. Do not add a `Co-Authored-By` line to the commit.

VERIFY (run each at the end and paste the result in the report):
1. `uv run python scripts/check.py`: 4 of 4 PASS and `326 passed`.
2. `uv run pre-commit run --all-files`: every hook Passed or Skipped.
3. `git diff --stat main...HEAD`: exactly the three files above.
4. `git hash-object README.md sites/lsgkerala_websites.toml tests/test_http_client.py`: prints, in this order, `2af4f020a5292dbb5a2f5e7c3743693063d33293`, `07fcf63aa6065a577b15e1777cb91b020403d7d1`, `3628f94cc86ae17bcd9cd247dca732324b9d9be1`.
5. `git log --format='%h %s' main..HEAD`: exactly one commit; `git log -1 --format=%B | head -c 5` (in Git Bash) prints `docs(`.
6. `git status --short`: empty.

COMMIT (exact message):

```text
docs(s02_publish_readme_user_agent): repo link in the User-Agent and an up-to-date README

The User-Agent now names the public repo, as spec section 6 asks once
the project is published. The README's Status and usage sections now
describe the finished MVP and show the recheck command.
```

REPORT (use exactly this format):
1. Starting state check: pass or fail, with details.
2. Step 2: the pasted test summary showing the test failing first.
3. Changes per file, in a line or two each.
4. VERIFY results 1 to 6, each with the pasted output.
5. Hooks that changed files, and which files.
6. Commit hash and branch.
7. Questions (anything unclear; nothing decided on your own).
8. Noticed but not touched.
