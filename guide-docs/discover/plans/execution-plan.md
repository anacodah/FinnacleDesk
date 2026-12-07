# Module 5: Execution Plan

## Files to change

### `links.py` (modify)
Fill in the four empty functions with their implementations:

1. **`sign(payload, key)`** - Import `hmac` and `hashlib`. Use `hmac.new(key, payload.encode('utf-8'), hashlib.sha256).hexdigest()` to produce the 64-character hex signature.

2. **`make_token(claim_id, decision, expires_at, key)`** - Build the unsigned part as `f"{claim_id}.{decision}.{expires_at}"`, then call `sign()` on it, and return `f"{unsigned}.{signature}"`.

3. **`check_token(token, key, now)`** - 
   - Parse the token with a regex matching the form `(EXP-\d+)\.(approve|reject)\.(\d{1,12})\.([0-9a-f]{64})`.
   - If the form is invalid, return `("invalid", "", "")`.
   - Extract the claim_id, decision, expires_at, and signature.
   - If `now >= int(expires_at)`, return `("expired", claim_id, decision)`.
   - Recompute the signature using `sign()` on the first three parts.
   - Use `hmac.compare_digest()` to compare signatures. If they don't match, return `("invalid", "", "")`.
   - If everything is valid, return `("ok", claim_id, decision)`.

4. **`record_decision(conn, claim_id, new_status)`** - 
   - Execute `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'` with parameters `(new_status, claim_id)`.
   - Use `cursor.rowcount` to check if one row was changed.
   - Return `True` if `rowcount == 1`, `False` otherwise.
   - Do NOT commit.

## Tests to run

### Module 5 tests
Run `uv run pytest tests/test_module5.py` to verify all eight test functions pass:
- `test_the_signature_is_hmac_sha256_in_hex`
- `test_a_good_link_works`
- `test_a_changed_letter_is_refused`
- `test_a_link_signed_with_another_key_is_refused`
- `test_a_badly_formed_token_is_refused`
- `test_an_expired_link_is_refused`
- `test_the_first_click_records_the_decision`
- `test_a_second_click_changes_nothing`
- `test_a_claim_that_is_not_waiting_is_never_changed`

### All tests
Run `uv run pytest` to ensure no earlier module's tests broke.

### Integration tests
1. Run `uv run approvals.py list` to see a waiting claim with Approve and Reject links (file RC-10 as E013 first if needed).
2. Run `uv run approvals.py decide "<approve link>"` to verify "Decision recorded: approved".
3. Run the same command again to verify "Decision already recorded" (no change).

### Code quality
Run `uv run check.py` to verify all style and type checks pass.

## What we will NOT do

- **Not changing given files:** `approvals.py`, `approval_pages.py`, and `tests/test_module5.py` are locked. We only modify `links.py`.
- **Not creating the key or database:** `approvals.py` already handles key generation and database setup.
- **Not building HTML pages:** The manager's pages already exist in `approval_pages.py`.
- **Not adding web routes:** The routes `/manager` and `/approve` are already registered.
- **Not validating database consistency in links.py:** The check that the token's expiry matches what's stored is in `approvals.py`'s `check_token()` wrapper, not in our `links.check_token()`.

## Unit of work

This is one unit: four small functions that work together as a signing and verification system. They must all be implemented for the module to work, since they call each other (`make_token` calls `sign`, `check_token` calls `sign`, and `approvals.py` calls all four).
