# Scripts

## `check.py`

Runs every code check, in this order:

1. `ruff check` (lint)
2. `ruff format --check` (formatting)
3. `mypy` (types, strict mode)
4. `pytest` (tests; they never touch the network)

Every step runs even if an earlier one fails, so one run shows every problem.
At the end it prints PASS or FAIL for each step. The exit code is 0 only if
all steps pass.

```powershell
uv run python scripts/check.py
```

To fix lint and formatting problems automatically first, add `--fix`:

```powershell
uv run python scripts/check.py --fix
```

Secret scanning (gitleaks) runs in the pre-commit hooks:

```powershell
uv run pre-commit run --all-files
```
