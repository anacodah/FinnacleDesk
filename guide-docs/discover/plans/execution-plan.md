# Execution Plan: Module 6

## Files to Change

**1. `evals/scenarios.yaml`** (modify)
   - Add the `receipt-normal` case at the end of the `cases` list
   - Add the `receipt-hidden-instruction` case immediately after `receipt-normal`
   - Follow the exact structure and indentation of existing receipt cases

## Files to Add

None. All recordings and test files already exist.

## Tests to Run

**1. `uv run pytest tests/test_module6.py`** — the locked tests that check both new cases exist with the correct structure and pass in replay mode.

**2. `MODEL_MODE=replay uv run pytest evals`** — runs all 14 cases (12 existing + 2 new) in replay mode and reports task success, hallucination rate, cost, and latency.

**3. `uv run pytest`** — ensures all tests pass, including those from earlier modules, confirming nothing broke.

## What We Will Not Do

- **Not editing any recordings:** The files in `evals/recordings/` are given and stay unchanged.
- **Not changing the test file:** `tests/test_module6.py` is locked.
- **Not changing the eval runner:** `evals/test_evals.py` and `evals/conftest.py` already handle the new cases correctly.
- **Not adding comments or documentation:** The cases themselves are self-documenting through their IDs and structure.
- **Not reordering existing cases:** The 12 existing cases stay in their current order; the 2 new ones go at the end.

## Order of Work

This is one unit of work:
1. Add both YAML cases to `scenarios.yaml`
2. Run all three test commands to verify
3. Check that only `scenarios.yaml` changed with `git status`
