# Execution Plan: Module 4

## Files to Change

**claim_rules.py**
- Replace the `raise NotImplementedError` in `decide_claim()` with the implementation
- Add helper function `_normalize_vendor(vendor: str) -> str` to handle case-insensitive comparison with whitespace normalization
- Build the duplicate set from earlier_claims
- Check FIN-001 (meal limit), FIN-003 (deadline), FIN-008 (duplicate) in that order
- Return the decision dict with all three checks

No other files change.

## Tests to Write

No new test files. The locked tests in `tests/test_module4.py` cover all the requirements:
- Meal limit at, under, and over the limit
- Different limits by grade
- Unknown grade
- Deadline at 30 days (passes) and 31 days (fails)
- Duplicate with matching vendor and date
- Same vendor on different date (not a duplicate)
- Multiple rules failing (duplicate wins for decided_by)
- Check structure (rule_id, name, checked, passed)

## Tests to Run

1. `uv run pytest tests/test_module4.py` — the locked tests for this module
2. `uv run pytest` — all tests including earlier modules
3. `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` — integration test, should give "Approved automatically (AUTO-001)"
4. `uv run check.py` — linting and formatting

## What We Will Not Do

- Change any other files (claim_decision.py, the test file, the receipt reader, the claims store)
- Add validation logic (the caller validates inputs)
- Add logging or error handling beyond what the pure function contract requires
- Optimize beyond the required set-based duplicate detection
