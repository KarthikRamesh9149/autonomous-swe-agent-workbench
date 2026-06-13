# Python Data Pipeline Buggy

CSV processing demo with intentional bugs:
- Parser fails on quoted commas.
- Null revenue values become zero silently.
- Timezone dates are parsed inconsistently.
- Duplicate customer rows are not detected.

Run tests with `python -m pytest`.
