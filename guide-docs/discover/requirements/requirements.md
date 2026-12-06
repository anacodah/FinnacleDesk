# Requirements: Module 4 — decide_claim()

## Goal

Implement `decide_claim()` in `claim_rules.py` to decide whether a confirmed expense claim is approved, refused, or sent for manager review. The decision uses three finance rules applied in code, not AI, so the logic cannot be manipulated by text on a receipt.

## Functional Requirements

### FR1: Check the meal limit (FIN-001)
The claim amount must be at or under the meal limit for the employee's grade. The limits come from the `rules["meal_limit"]` dict, keyed by grade string ("1", "2", "3"). If the grade has no entry in the dict or the grade is empty, the limit is unknown: send to manager review. If the amount is over the limit, send to manager review. If at or under, the check passes.

**Test:** `test_exactly_at_the_meal_limit_passes()`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval()`, `test_the_limit_depends_on_the_grade()`, `test_no_known_limit_for_the_grade_goes_to_the_manager()`.

### FR2: Check the age deadline (FIN-003)
The expense date must be at most `rules["max_age_days"]` old. Calculate the age as `(today - expense_date).days`. If the age is greater than the limit (31 days when the limit is 30), refuse the claim with `decided_by` set to "FIN-003". Otherwise the check passes.

**Test:** `test_thirty_days_old_passes()`, `test_thirty_one_days_old_is_refused_by_fin_003()`.

### FR3: Check for duplicates (FIN-008)
If the employee has already filed a claim with the same vendor and expense date, refuse the new claim with `decided_by` set to "FIN-008". Vendor names are compared case-insensitively with extra spaces removed: "Cafe  Aroma " matches "CAFE AROMA". Build a set of `(normalized_vendor, expense_date)` tuples from `earlier_claims` once, so each duplicate check is a single set lookup.

**Test:** `test_a_duplicate_is_refused_by_fin_008()`, `test_same_vendor_on_another_day_is_not_a_duplicate()`.

### FR4: Return the decision and audit trail
Return a dict with three keys:
- `"decision"`: one of "approved", "refused", or "manager_review"
- `"decided_by"`: the rule ID that made the final decision ("AUTO-001" if approved, "FIN-003" or "FIN-008" if refused, "" if manager review)
- `"checks"`: a list of three dicts, one per rule in order (FIN-001, FIN-003, FIN-008), each with `rule_id`, `name`, `checked` (a string describing what was compared), and `passed` (boolean)

If all three checks pass, return "approved" with `decided_by` "AUTO-001". If any check fails, determine the outcome: a failed duplicate or deadline check is a refusal; a failed meal limit check is manager review. When multiple rules fail, the duplicate check "wins" for `decided_by`.

**Test:** `test_a_claim_that_passes_all_three_rules_is_approved()`, `test_a_duplicate_wins_over_the_deadline()`, `test_each_check_says_what_was_compared()`.

## Guardrails

**G1: Pure function, no side effects.** `decide_claim()` takes all its inputs as arguments and performs no I/O: no AI call, no file read, no database query, no system clock. This makes it deterministic and easy to test.

**G2: Conservative on approval.** Anything not clearly fine goes to manager review, never to automatic approval. Examples: amount over the limit, grade not in the meal_limit dict, grade is an empty string.

**G3: Date comparison as dates, not strings.** Parse the expense_date string (YYYY-MM-DD format) to a `datetime.date` object before comparing with `today`. This prevents bugs from string comparison ("2026-11-08" < "2026-11-9" would be true as strings).

**G4: Efficient duplicate detection.** Build the duplicate set once from `earlier_claims`, not inside a loop. Each duplicate check is O(1), so the function scales to employees with many prior claims.

## How Each Requirement Will Be Tested

- **FR1 (meal limit):** Unit tests with claims at, under, and over the limit for each grade, and with an unknown grade.
- **FR2 (deadline):** Unit tests with claims exactly 30 days old (passes) and 31 days old (refused).
- **FR3 (duplicates):** Unit tests with an earlier claim matching vendor and date (refused), and matching vendor only (approved).
- **FR4 (decision shape):** Unit test verifies the returned dict has the correct keys, that all three checks are present, and that `checked` is a non-empty string.
- **Integration:** `uv run ask.py --receipt receipts/RC-14.png --as E012` followed by `uv run ask.py "Yes, file it" --as E012` results in automatic approval (AUTO-001).
- **Full suite:** `uv run pytest tests/test_module4.py` and `uv run pytest` both pass.
- **Code quality:** `uv run check.py` passes (linting, formatting).
