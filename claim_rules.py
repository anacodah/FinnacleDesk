"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

from datetime import date


def _normalize_vendor(vendor: str) -> str:
    """Normalize vendor name for case-insensitive comparison: lowercase, collapse spaces."""
    return " ".join(vendor.lower().split())


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: this employee's claims already on file, each with vendor and expense_date.
    today: the course's business date.

    The three rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if an earlier claim has the same vendor and date. Vendors match
      ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date) pairs from earlier_claims, so each check is one lookup.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all three rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, or no
      limit known for the grade): anything not clearly fine goes to a person, never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    # Build duplicate detection set once
    earlier_set = {(_normalize_vendor(c["vendor"]), c["expense_date"]) for c in earlier_claims}
    
    checks = []
    
    # FIN-001: Check meal limit
    grade = claim["grade"]
    amount = claim["amount"]
    meal_limits = rules["meal_limit"]
    
    if grade in meal_limits:
        limit = meal_limits[grade]
        passed_limit = amount <= limit
        checks.append({
            "rule_id": "FIN-001",
            "name": "Meal limit for grade",
            "checked": f"amount {amount} against limit {limit} for grade {grade}",
            "passed": passed_limit
        })
    else:
        # No known limit for this grade -> manager review
        checks.append({
            "rule_id": "FIN-001",
            "name": "Meal limit for grade",
            "checked": f"grade {grade!r} has no meal limit",
            "passed": False
        })
    
    # FIN-003: Check deadline
    expense_date = date.fromisoformat(claim["expense_date"])
    age_days = (today - expense_date).days
    max_age = rules["max_age_days"]
    passed_deadline = age_days <= max_age
    
    checks.append({
        "rule_id": "FIN-003",
        "name": "Expense age deadline",
        "checked": f"age {age_days} days against limit {max_age} days",
        "passed": passed_deadline
    })
    
    # FIN-008: Check for duplicate
    vendor_normalized = _normalize_vendor(claim["vendor"])
    duplicate_key = (vendor_normalized, claim["expense_date"])
    is_duplicate = duplicate_key in earlier_set
    
    checks.append({
        "rule_id": "FIN-008",
        "name": "Duplicate claim check",
        "checked": f"vendor '{claim['vendor']}' on {claim['expense_date']} against earlier claims",
        "passed": not is_duplicate
    })
    
    # Determine decision and decided_by
    all_passed = all(c["passed"] for c in checks)
    
    if all_passed:
        decision = "approved"
        decided_by = "AUTO-001"
    elif is_duplicate:
        # Duplicate refusal wins over other failures
        decision = "refused"
        decided_by = "FIN-008"
    elif not passed_deadline:
        decision = "refused"
        decided_by = "FIN-003"
    else:
        # Meal limit failed or unknown grade
        decision = "manager_review"
        decided_by = ""
    
    return {"decision": decision, "decided_by": decided_by, "checks": checks}
