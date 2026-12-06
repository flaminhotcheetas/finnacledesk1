"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

from datetime import date, datetime


def _normalize_vendor(vendor: str) -> str:
    """Normalize vendor name: strip, collapse spaces, lowercase."""
    # Strip leading/trailing spaces
    normalized = vendor.strip()
    # Collapse multiple spaces into one
    while "  " in normalized:
        normalized = normalized.replace("  ", " ")
    # Convert to lowercase
    return normalized.lower()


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
    # Step 3: Build duplicate detection set
    duplicate_set = {
        (_normalize_vendor(ec["vendor"]), ec["expense_date"])
        for ec in earlier_claims
    }

    # Step 4: Parse expense date
    expense_date = datetime.strptime(claim["expense_date"], "%Y-%m-%d").date()

    # Step 5: Check FIN-001 (meal limit)
    grade = claim["grade"]
    meal_limits = rules["meal_limit"]
    
    if grade in meal_limits:
        limit = meal_limits[grade]
        amount = claim["amount"]
        fin001_passed = amount <= limit
        fin001_checked = f"₹{amount:,.2f} against limit ₹{limit:,.2f} for grade {grade}"
    else:
        fin001_passed = False
        fin001_checked = f"grade '{grade}' has no known meal limit"
    
    fin001_check = {
        "rule_id": "FIN-001",
        "name": "Meal limit for grade",
        "checked": fin001_checked,
        "passed": fin001_passed
    }

    # Step 6: Check FIN-003 (deadline)
    age_days = (today - expense_date).days
    max_age_days = rules["max_age_days"]
    fin003_passed = age_days <= max_age_days
    fin003_check = {
        "rule_id": "FIN-003",
        "name": "Within deadline",
        "checked": f"{age_days} days old, deadline is {max_age_days} days",
        "passed": fin003_passed
    }

    # Step 7: Check FIN-008 (duplicate)
    normalized_vendor = _normalize_vendor(claim["vendor"])
    is_duplicate = (normalized_vendor, claim["expense_date"]) in duplicate_set
    fin008_passed = not is_duplicate
    fin008_check = {
        "rule_id": "FIN-008",
        "name": "Not a duplicate",
        "checked": f"vendor '{claim['vendor']}' on {claim['expense_date']}",
        "passed": fin008_passed
    }

    # Step 9: Build checks list in order
    checks = [fin001_check, fin003_check, fin008_check]

    # Step 8: Determine decision and decided_by
    if not fin008_passed:
        # Duplicate - highest priority refusal
        decision = "refused"
        decided_by = "FIN-008"
    elif not fin003_passed:
        # Past deadline - second priority refusal
        decision = "refused"
        decided_by = "FIN-003"
    elif not fin001_passed:
        # Over limit or no known limit - manager review
        decision = "manager_review"
        decided_by = ""
    else:
        # All three rules pass
        decision = "approved"
        decided_by = "AUTO-001"

    return {"decision": decision, "decided_by": decided_by, "checks": checks}
