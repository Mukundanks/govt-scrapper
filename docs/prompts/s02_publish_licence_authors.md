# Prompt s02_publish_licence_authors: MIT licence and authors, before the first public push

| Field | Value |
| --- | --- |
| Prompt ID | `s02_publish_licence_authors` |
| Sprint | 2, between the pipeline and web phases (publishing preparation) |
| Engineer | Engineer A (built the skeleton and `pyproject.toml`) |
| Branch | `feature/s02_publish_licence_authors`, from `main` (it ran from `1f7ff6f`, the commit that added this prompt), in its own worktree |
| Status | Merged (`9e8a2b5`, fast-forward, 2026-12-07; pushed to GitHub as the first public `main`) |
| Written by | Manager, 2026-12-07 |
| Decisions | Client, 2026-12-07: licence MIT; D-001 closed: `authors` = the client (Mukundanks) and Claude (Anthropic) as co-author, names only |

## Before you run this (client only)

1. Fast-forward `main` to the manager's commit that adds this prompt (the manager gives the command).
2. Create the worktree (PowerShell):

   ```powershell
   git -C D:\Study\open_source\scrapper worktree add -b feature/s02_publish_licence_authors D:\Study\open_source\scrapper_worktrees\s02_publish_licence_authors main
   ```

3. Open a new Claude Code session with that folder as its working folder and paste everything below the line.

## Manager pre-flight (2026-12-07, not for the engineer)

Done on a scratch clone at `a0f97e8` with exactly the changes below: `uv sync` leaves `uv.lock` unchanged; `uv build` (uv_build 0.13) accepts `license = "MIT"` and `license-files`, and the wheel metadata shows `License-Expression: MIT`, `License-File: LICENSE`, `Author: Mukundanks, Claude (Anthropic)`, and keeps `Private :: Do Not Upload`; check script 4 of 4 PASS, 272 tests; pre-commit all Passed or Skipped. Hashes: `LICENSE` `1b4875316aafa347503a0b6436e13e298aeac3e3`, `pyproject.toml` `76b7964647ec979d7d0ffd682dfeeefe56756fdb`, `README.md` `ff7944cb411fecb7ff028647488ae2a0f996989f`.

---

TASK: Add the MIT licence and the authors to the project (`LICENSE`, `pyproject.toml`, `README.md`) exactly as given below, and nothing else.

BACKGROUND:
- The client is about to publish this repository on GitHub. He chose the MIT licence, and to list himself (Mukundanks) as author with Claude (Anthropic) as co-author, names only, no email (closes D-001 in `docs/MISTAKES_AND_DRIFTS.md`).
- The copyright line names only the client: copyright belongs to a person, and the co-author credit goes in `authors` and the README.
- The two saved sample pages (`docs/source_samples/` and `tests/fixtures/lsgkerala_websites/`) are copies of public pages of lsgkerala.gov.in. The MIT licence covers this project's own work, not those copies; the README says so.
- `Private :: Do Not Upload` stays in the classifiers: publishing on GitHub is not publishing on PyPI.

DO EXACTLY THIS:

1. Check the starting state: `uv sync`, then `git status --short` prints nothing; `git branch --show-current` is `feature/s02_publish_licence_authors`; `git rev-parse HEAD` equals `git rev-parse main`; `git ls-files docs/prompts/s02_publish_licence_authors.md` prints the path; `uv run python scripts/check.py` shows 4 of 4 PASS and `272 passed`. If anything differs, stop and report.

2. Create `LICENSE` in the project root with exactly this text (LF line endings, one line break at the end, no other text):

   ```text
   MIT License

   Copyright (c) 2026 Mukundanks

   Permission is hereby granted, free of charge, to any person obtaining a copy
   of this software and associated documentation files (the "Software"), to deal
   in the Software without restriction, including without limitation the rights
   to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
   copies of the Software, and to permit persons to whom the Software is
   furnished to do so, subject to the following conditions:

   The above copyright notice and this permission notice shall be included in all
   copies or substantial portions of the Software.

   THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
   IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
   FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
   AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
   LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
   OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
   SOFTWARE.
   ```

   `git hash-object LICENSE` must print `1b4875316aafa347503a0b6436e13e298aeac3e3`.

3. In `pyproject.toml`, directly after the line `requires-python = ">=3.12"`, insert these lines, and change nothing else:

   ```toml
   license = "MIT"
   license-files = ["LICENSE"]
   authors = [
       { name = "Mukundanks" },
       { name = "Claude (Anthropic)" },
   ]
   ```

   `git hash-object pyproject.toml` must print `76b7964647ec979d7d0ffd682dfeeefe56756fdb`. Run `uv sync`; `git status --short` must not list `uv.lock`.

4. In `README.md`, replace exactly this block:

   ```markdown
   ## Licence

   Licence: not chosen yet.
   ```

   with exactly this block, and change nothing else:

   ```markdown
   ## Licence

   MIT. See [LICENSE](LICENSE).

   The two saved sample pages (`docs/source_samples/` and `tests/fixtures/lsgkerala_websites/`) are copies of public pages of lsgkerala.gov.in, kept for testing. They are not covered by the MIT licence.

   ## Authors

   Mukundanks, with Claude (Anthropic) as co-author.
   ```

   `git hash-object README.md` must print `ff7944cb411fecb7ff028647488ae2a0f996989f`.

5. Run `uv run python scripts/check.py` (4 of 4 PASS, `272 passed`). Stage the three files, run `uv run pre-commit run --all-files` (every hook Passed or Skipped), then commit from Git Bash with `git commit -F - <<'EOF'` ... `EOF`, using the exact message under COMMIT.

DO NOT:
- Do not change any file other than `LICENSE` (new), `pyproject.toml` and `README.md`. Do not change `uv.lock`; if `uv sync` changes it, stop and report.
- Do not add an email address anywhere. Do not remove `Private :: Do Not Upload`. Do not add licence headers to source files.
- Do not loosen any tool setting. Do not use `--no-verify`. Do not push, add a remote, merge, rebase, amend, or create other branches. If a commit goes wrong, stop and report.
- Do not contact any live website. Do not add a `Co-Authored-By` line to the commit.
- Do not make decisions of your own; anything unclear is a question in the report.

VERIFY (paste each result in the report):
1. `uv run python scripts/check.py`: 4 of 4 PASS and `272 passed`.
2. `uv run pre-commit run --all-files`: every hook Passed or Skipped.
3. `git diff --stat main...HEAD`: exactly `LICENSE`, `README.md`, `pyproject.toml`.
4. `git hash-object LICENSE pyproject.toml README.md`: the three values above, in this order.
5. `git log --format='%h %s' main..HEAD`: one commit; `git log -1 --format=%B HEAD | head -c 5` prints `chore`.
6. `git log -1 --format=%ae HEAD` ends with `users.noreply.github.com` (do not paste the address itself; just say yes or no).
7. `git ls-files --eol LICENSE pyproject.toml README.md`: all `i/lf`. `git status --short`: empty.

COMMIT (exact message):

```text
chore(s02_publish_licence_authors): add the MIT licence and the authors

LICENSE (MIT), license and authors in pyproject.toml, and the licence and
authors sections of the README. The saved sample pages are not covered.
```

REPORT (use exactly this format):
1. Starting state check: pass or fail, with details.
2. Changes per file.
3. VERIFY results 1 to 7.
4. Hooks that changed files, and which files.
5. Commit hash and branch.
6. Questions.
7. Noticed but not touched.
