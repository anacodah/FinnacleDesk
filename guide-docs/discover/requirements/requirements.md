# Module 5: Requirements

## Goal
Fill in four functions in `links.py` so the manager can decide claims through signed Approve and Reject links. Each link carries an HMAC-SHA256 signature that prevents forgery. Only the first click counts: if the manager clicks Approve twice, or Approve then Reject, the second click changes nothing.

## Functional Requirements

### FR1: Sign a payload with HMAC-SHA256
`sign(payload, key)` returns the HMAC-SHA256 of the payload (UTF-8 bytes) with the given key, as 64 lowercase hexadecimal characters.

**Test:** `uv run pytest tests/test_module5.py::test_the_signature_is_hmac_sha256_in_hex` checks that the signature for a known payload and key matches the expected value, that different payloads and keys produce different signatures, and that every character is hexadecimal.

### FR2: Build a signed token
`make_token(claim_id, decision, expires_at, key)` returns a token with the form `claim_id.decision.expires_at.signature`, where the signature is the result of `sign()` over the first three parts joined by dots.

**Test:** `uv run pytest tests/test_module5.py::test_a_good_link_works` checks that the token starts with the claim ID and decision, has three dots, and that `check_token()` accepts it.

### FR3: Validate a token
`check_token(token, key, now)` returns a tuple `(outcome, claim_id, decision)`. The outcome is:
- `"invalid"` if the token doesn't match the form `EXP-\d+.(approve|reject).\d{1,12}.[0-9a-f]{64}`, or if the signature doesn't match (compared with `hmac.compare_digest`, never `==`). Return `("invalid", "", "")`.
- `"expired"` if `now >= expires_at`. Return `("expired", claim_id, decision)` with the actual values from the token.
- `"ok"` otherwise. Return `("ok", claim_id, decision)`.

Validation happens in this order: form, then expiry, then signature. This fails fast on garbage input and only does the expensive signature check on well-formed, non-expired tokens.

**Tests:**
- `uv run pytest tests/test_module5.py::test_a_good_link_works` checks that a valid token returns `("ok", claim_id, decision)`.
- `test_a_changed_letter_is_refused` checks four kinds of tampering (signature, decision, claim, expiry).
- `test_a_link_signed_with_another_key_is_refused` checks wrong key.
- `test_a_badly_formed_token_is_refused` checks empty string, missing parts, wrong decision, and nonsense.
- `test_an_expired_link_is_refused` checks both `now - 1` and `now == expires_at`.

### FR4: Record the manager's decision exactly once
`record_decision(conn, claim_id, new_status)` updates the claim's status and sets `decided_by` to `'manager'` only if the claim's status is still `'manager_review'`. It returns `True` if this click was first (one row changed), `False` if someone already decided (zero rows changed). It does NOT commit; the caller owns the transaction.

The implementation is one guarded UPDATE: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`. The WHERE clause makes "first click wins" automatic: two clicks at the same moment can't both change the row, because only the first one finds `status = 'manager_review'`.

**Tests:**
- `uv run pytest tests/test_module5.py::test_the_first_click_records_the_decision` checks that the first call returns `True` and writes the status and decided_by.
- `test_a_second_click_changes_nothing` checks that the second call returns `False` and leaves the first decision.
- `test_a_claim_that_is_not_waiting_is_never_changed` checks that a claim with status `'refused'` returns `False` and stays refused.

## Guardrails

**G1: Links cannot be forged or altered**  
Every token includes an HMAC-SHA256 signature over the claim ID, decision, and expiry. HMAC is a keyed hash: without the secret key (held only by the desk in `data/approval.key`), an attacker cannot produce a valid signature. Changing any character in the token breaks the signature. The signature check uses `hmac.compare_digest()`, which takes constant time regardless of how many characters match, so an attacker cannot learn the signature byte by byte by measuring response times.

**Enforced by:** `check_token()` refuses any token whose signature doesn't match, and `sign()` uses Python's `hmac` module with SHA256.

**G2: Only the first decision counts**  
If the manager clicks Approve twice, or Approve then Reject, the second click does nothing. Even if two clicks arrive at the exact same moment (concurrent requests), only one of them changes the claim's status.

**Enforced by:** `record_decision()` uses a single UPDATE with `WHERE status = 'manager_review'`. The database's transaction isolation ensures that only one concurrent UPDATE finds the row in that state; the rest change zero rows and return `False`.

**G3: The signing key never leaves the server**  
The key is never printed, logged, committed to git, or sent over the network. It lives in `data/approval.key` (already in `.gitignore`), read only by `approvals.py` and passed to the functions in `links.py` as a bytes argument.

**Enforced by:** The code never prints or logs the key. The Finish checklist includes a key check on staged files. The `.gitignore` file already excludes `data/approval.key`.

## Out of Scope
- Creating or serving the HTML pages (already done in `approval_pages.py`).
- Storing approval requests and their expiry (already done in `approvals.py`).
- Generating the secret key (already done in `approvals.py`).
- Checking that the expiry in the token matches what's stored in the database (done by `approvals.py`'s wrapper around `check_token()`).
