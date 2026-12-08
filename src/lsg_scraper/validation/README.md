# validation

Owner: Engineer B
Sprint: 1
Job: The checks in spec section 5.
May import: `lsg_scraper.config`, `lsg_scraper.parsing` and `lsg_scraper.processing` only.

## Files

- `checks.py`: `run_checks`, `CheckResult` and `ValidationReport`. Every check of spec section 5 runs, even after a failure, and gives one result with the expected and found values. Letter counts and unique columns give one result each. Pages are named by number, counted from 1. Check 9, "Clean text" (client decision O-45), refuses any value with a line break, tab, other control character or extra spaces.
