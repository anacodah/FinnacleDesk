# Module 5: Requirements Verification Questions

## Question 1: Token expiry boundary
When checking if a token has expired, should a token whose expiry timestamp equals the current time be considered expired or still valid?

**Options:**
A. Equal to expiry = still valid (expire only when `now > expires_at`)
B. Equal to expiry = expired (expire when `now >= expires_at`) ✓ **Recommended**
C. Other (please describe)

**Why recommended:** The test `test_an_expired_link_is_refused()` checks both `NOW - 1` (clearly expired) and `NOW` (equal), and expects both to be expired. This matches common practice where "expires at X" means "valid until just before X".

[Answer]: B

## Question 2: Token validation order
When validating a token in `check_token()`, in what order should we check the conditions?

**Options:**
A. Form first, then signature, then expiry
B. Signature first (most expensive), then form, then expiry
C. Form first, then expiry, then signature ✓ **Recommended**
D. Other (please describe)

**Why recommended:** Checking the form (regex match) is cheapest and fails fast on garbage input. Expiry comes next because it's cheaper than signature verification. The signature check using `compare_digest` happens last and only on well-formed, non-expired tokens.

[Answer]: C

## Question 3: Invalid token result for expired tokens
When a token is expired but otherwise valid (correct form and signature), should we return the claim_id and decision, or empty strings?

**Options:**
A. Return the actual claim_id and decision (since they're valid)  ✓ **Recommended**
B. Return empty strings (like for invalid tokens)
C. Other (please describe)

**Why recommended:** The test `test_an_expired_link_is_refused()` expects `("expired", "EXP-0035", "reject")` with the actual claim and decision. This lets the calling code tell the user "this link for claim EXP-0035 has expired" rather than just "invalid link".

[Answer]: A

---

## Assumptions

1. **Claim ID format:** Claim IDs match the pattern `EXP-\d+` (EXP- followed by digits), as shown in the tests and TOKEN_PATTERN in approvals.py.

2. **Decision values:** Only "approve" and "reject" are valid decisions, as defined in approvals.py's DECISIONS dict.

3. **Signature format:** The signature is exactly 64 lowercase hexadecimal characters (HMAC-SHA256 produces 32 bytes = 64 hex chars).

4. **Expiry format:** The expiry is an integer timestamp (seconds since Unix epoch) written as 1-12 digits, as shown in TOKEN_PATTERN.

5. **record_decision() idempotency:** If record_decision() is called on a claim that's already been decided (status is not 'manager_review'), it returns False and changes nothing, regardless of whether the new decision matches the old one.

6. **No validation beyond the contract:** check_token() validates form, signature, and expiry only. It does NOT check if the claim exists in the database or if the expiry matches what's stored—that's approvals.py's job, as shown in its check_token() wrapper.
