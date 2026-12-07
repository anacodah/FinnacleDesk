# Module 5: Code Generation Plan

## Steps

- [x] **Step 1:** Add imports to `links.py`
  - Import `hmac` for HMAC signature generation
  - Import `hashlib` for SHA256
  - Import `re` for regex pattern matching

- [x] **Step 2:** Implement `sign(payload, key)`
  - Use `hmac.new(key, payload.encode('utf-8'), hashlib.sha256)` to create the HMAC
  - Call `.hexdigest()` to get the 64-character lowercase hex string
  - Return the hex string

- [x] **Step 3:** Implement `make_token(claim_id, decision, expires_at, key)`
  - Build the unsigned part: `f"{claim_id}.{decision}.{expires_at}"`
  - Call `sign(unsigned, key)` to get the signature
  - Return `f"{unsigned}.{signature}"`

- [x] **Step 4:** Implement `check_token(token, key, now)` - form validation
  - Define regex pattern: `r"^(EXP-\d+)\.(approve|reject)\.(\d{1,12})\.([0-9a-f]{64})$"`
  - Use `re.match()` to parse the token
  - If no match, return `("invalid", "", "")`
  - Extract groups: claim_id, decision, expires_at_str, provided_signature

- [x] **Step 5:** Implement `check_token(token, key, now)` - expiry check
  - Convert `expires_at_str` to int
  - If `now >= expires_at`, return `("expired", claim_id, decision)`

- [x] **Step 6:** Implement `check_token(token, key, now)` - signature verification
  - Rebuild the unsigned part: `f"{claim_id}.{decision}.{expires_at_str}"`
  - Call `sign(unsigned, key)` to compute the expected signature
  - Use `hmac.compare_digest(expected_signature, provided_signature)` to compare
  - If signatures don't match, return `("invalid", "", "")`
  - If signatures match, return `("ok", claim_id, decision)`

- [x] **Step 7:** Implement `record_decision(conn, claim_id, new_status)`
  - Execute the UPDATE query: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
  - Pass parameters: `(new_status, claim_id)`
  - Get the cursor from `conn.execute()`
  - Check `cursor.rowcount`
  - Return `True` if rowcount is 1, `False` otherwise
  - Do NOT call `conn.commit()`

- [x] **Step 8:** Run module 5 tests
  - Execute `uv run pytest tests/test_module5.py`
  - Verify all 9 tests pass
  - Fix any failures before proceeding

- [x] **Step 9:** Run all tests
  - Execute `uv run pytest`
  - Verify no earlier tests broke
  - Fix any regressions

- [x] **Step 10:** Run integration tests
  - Check if a claim is waiting: `uv run approvals.py list`
  - If none, file RC-10: `uv run ask.py --receipt receipts/RC-10.png --as E013`, then `uv run ask.py "Yes, file it" --as E013`
  - Copy one Approve link from the output
  - Run `uv run approvals.py decide "<approve link>"`
  - Verify output: "Decision recorded: approved"
  - Run the same command again
  - Verify output: "Decision already recorded"

- [x] **Step 11:** Run code quality checks
  - Execute `uv run check.py`
  - Verify all checks pass
  - Fix any style or type issues
