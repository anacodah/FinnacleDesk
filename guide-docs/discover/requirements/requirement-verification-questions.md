# Requirement Verification Questions: Module 4

## Question 1: Duplicate check with same vendor and same date but different amounts
If an employee files two claims with the same vendor and same date but different amounts (for example correcting a mistake, or two separate meals at the same restaurant on the same day), should the second claim be refused as a duplicate?

- A. Yes, refuse as duplicate (vendor + date alone defines a duplicate)
- B. No, allow it (the duplicate check should include amount as well)
- C. Send to manager review (don't auto-refuse, but don't auto-approve either)
- D. Other (please describe)

**Recommended:** A
**Reason:** The docstring says "same vendor and date," with no mention of amount. Two meals at the same restaurant on the same day would use separate receipts with different totals, which the receipt reader would distinguish. This prevents someone from filing the same receipt twice.

[Answer]: A


## Question 2: Date comparison boundary
When a claim is exactly 30 days old (expense_date = today minus 30 days), does it pass or fail?

- A. Pass (30 days is within the limit)
- B. Fail (only claims under 30 days pass)
- C. Other (please describe)

**Recommended:** A
**Reason:** The docstring says "at most max_age_days old" and "30 days passes, 31 fails." The test file also confirms this with `test_thirty_days_old_passes()`.

[Answer]: A


## Question 3: Order of refusal when multiple rules fail
If a claim is both a duplicate and past the deadline, which rule should be reported in `decided_by`?

- A. FIN-008 (duplicate check comes last, so it wins)
- B. FIN-003 (deadline check comes first in the sequence that fails)
- C. Report both rule IDs somehow
- D. Other (please describe)

**Recommended:** A
**Reason:** The test `test_a_duplicate_wins_over_the_deadline()` explicitly checks that `decided_by` is "FIN-008" when both rules fail. This means we check in order but report the last failure.

[Answer]: A


## Question 4: Empty or whitespace-only vendor names
If a claim has a vendor name that is empty or only whitespace (from a failed OCR read, for example), how should decide_claim handle it?

- A. Treat it as a valid vendor name (empty string or single space)
- B. Send to manager review
- C. It won't happen (claim_decision.py validates before calling decide_claim)
- D. Other (please describe)

**Recommended:** A
**Reason:** decide_claim is a pure function that works on what it receives. Validation of input quality happens in the caller. If two claims both have empty vendor names and the same date, they should be caught as duplicates.

[Answer]: A


## Question 5: Check result wording
The `"checked"` field in each check should describe what was compared. How specific should this be?

- A. Just the values: "2600 against 2500"
- B. The values with brief context: "amount ₹2,600 against meal limit ₹2,500 for grade 3"
- C. Keep it simple, test only verifies it's present and non-empty
- D. Other (please describe)

**Recommended:** C
**Reason:** The test only checks `assert check["checked"] and isinstance(check["passed"], bool)`, so the exact wording is not locked. We should include enough to make the check understandable in a decision log, but formatting like rupee symbols is handled upstream in claim_decision.py.

[Answer]: C


## Assumptions

1. **Vendor normalization is case-insensitive and strips extra spaces**, but preserves the internal words: "Cafe  Aroma " becomes "cafe aroma" for comparison, not "cafearoma".

2. **The expense_date in the claim and in earlier_claims is a string in YYYY-MM-DD format**, which we convert to datetime.date for comparison. The `today` argument is already a date object.

3. **The rules dict is well-formed**: meal_limit contains the grade keys as strings, and max_age_days is an integer. If a grade is missing from meal_limit, that means no limit is known, and the claim goes to manager review.

4. **All three checks are always present in the result**, even if an earlier check causes refusal. This gives a complete audit trail of what was evaluated.

5. **FIN-001 (meal limit) is checked first, FIN-003 (deadline) second, FIN-008 (duplicate) last.** A refusal is reported with the rule that caused it. If multiple rules fail, the duplicate check "wins" and is reported in decided_by.

6. **The amount in the claim is a number (int or float)**, already converted from the receipt. We compare it directly against the limit.
