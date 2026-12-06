# Code Generation Plan: Module 4

## Steps

- [x] **Step 1:** Add helper function `_normalize_vendor(vendor: str) -> str` that converts a vendor name to lowercase and collapses multiple spaces into single spaces for case-insensitive duplicate detection.

- [x] **Step 2:** Build the duplicate detection set at the start of `decide_claim()`: iterate through `earlier_claims`, normalize each vendor, and create a set of `(normalized_vendor, expense_date)` tuples.

- [x] **Step 3:** Implement FIN-001 meal limit check: look up the grade in `rules["meal_limit"]`, handle missing grades by going to manager review, compare the amount against the limit, and create the first check dict with rule_id, name, checked description, and passed boolean.

- [x] **Step 4:** Implement FIN-003 deadline check: parse the expense_date string to a date object, calculate the age in days as `(today - expense_date).days`, compare against `rules["max_age_days"]`, and create the second check dict.

- [x] **Step 5:** Implement FIN-008 duplicate check: normalize the claim's vendor, build the lookup key `(normalized_vendor, expense_date)`, check if it exists in the set, and create the third check dict.

- [x] **Step 6:** Determine the decision and decided_by: if all checks pass, return "approved" with "AUTO-001"; if the duplicate check fails, return "refused" with "FIN-008"; if the deadline check fails, return "refused" with "FIN-003"; if the meal limit check fails, return "manager_review" with "".

- [x] **Step 7:** Return the dict with keys `decision`, `decided_by`, and `checks` (the list of three check dicts).

- [x] **Step 8:** Run `uv run pytest tests/test_module4.py` and verify all tests pass.

- [x] **Step 9:** Run `uv run pytest` and verify all tests including earlier modules pass.

- [x] **Step 10:** Run the integration test: `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012`, verify the output includes "Approved automatically (AUTO-001)".

- [x] **Step 11:** Run `uv run check.py` and verify all checks pass.
