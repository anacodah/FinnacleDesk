"""Module 5: signed Approve and Reject links, and "first click wins". Plain Python, no web code.

approvals.py (given) holds the secret key, stores each link's expiry and shows the pages;
it calls these four functions.

A token looks like:  EXP-0035.approve.1795755245.<signature>
  claim ID . decision (approve or reject) . expiry (seconds since 1970, UTC) . signature
The signature is HMAC-SHA256, written as 64 hexadecimal characters, made with the secret key
over the first three parts joined by dots ("EXP-0035.approve.1795755245").
"""

import hmac
import hashlib
import re
import sqlite3


def sign(payload: str, key: bytes) -> str:
    """The HMAC-SHA256 of payload (as UTF-8) with key, as 64 lower-case hexadecimal characters."""
    return hmac.new(key, payload.encode('utf-8'), hashlib.sha256).hexdigest()


def make_token(claim_id: str, decision: str, expires_at: int, key: bytes) -> str:
    """claim_id.decision.expires_at.signature, where the signature is sign() of the first three parts."""
    unsigned = f"{claim_id}.{decision}.{expires_at}"
    signature = sign(unsigned, key)
    return f"{unsigned}.{signature}"


def check_token(token: str, key: bytes, now: int) -> tuple[str, str, str]:
    """Check a token. Return (outcome, claim_id, decision).

    outcome is "invalid" (wrong form: claim IDs look like EXP-0035, the decision is approve or
    reject, the expiry is digits, the signature is 64 hex characters; or a signature that doesn't
    match), "expired" (now is at or after the expiry), or "ok". For "invalid", return "" for
    claim_id and decision. Compare signatures with hmac.compare_digest, never with ==, so the
    time taken doesn't reveal how many characters matched.
    """
    # Step 4: Form validation
    pattern = r"^(EXP-\d+)\.(approve|reject)\.(\d{1,12})\.([0-9a-f]{64})$"
    match = re.match(pattern, token)
    if not match:
        return ("invalid", "", "")
    
    claim_id, decision, expires_at_str, provided_signature = match.groups()
    
    # Step 5: Expiry check
    expires_at = int(expires_at_str)
    if now >= expires_at:
        return ("expired", claim_id, decision)
    
    # Step 6: Signature verification
    unsigned = f"{claim_id}.{decision}.{expires_at_str}"
    expected_signature = sign(unsigned, key)
    if not hmac.compare_digest(expected_signature, provided_signature):
        return ("invalid", "", "")
    
    return ("ok", claim_id, decision)


def record_decision(conn: sqlite3.Connection, claim_id: str, new_status: str) -> bool:
    """Record the manager's decision only if the claim is still waiting. Return True if this click was first.

    Use one guarded UPDATE: set status to new_status and decided_by to 'manager' WHERE the claim_id
    matches AND status is still 'manager_review'. The row count says whether it changed a row:
    1 means this click was first; 0 means someone already decided, and nothing changes.
    Don't commit: approvals.py runs this inside its own transaction.
    """
    cursor = conn.execute(
        "UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'",
        (new_status, claim_id)
    )
    return cursor.rowcount == 1
