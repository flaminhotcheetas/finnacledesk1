# Code generation plan: Module 4

## File: `claim_rules.py`

### Step 1: Import datetime for date parsing
- [x] Add `from datetime import datetime` to the imports section (already has `from datetime import date`)

### Step 2: Helper function to normalize vendor names
- [x] Create `_normalize_vendor(vendor: str) -> str` function
- [x] Strip leading/trailing spaces with `.strip()`
- [x] Collapse multiple spaces into one using a loop or regex
- [x] Convert to lowercase with `.lower()`
- [x] This ensures "Cafe  Aroma ", "CAFE AROMA", and "cafe aroma" all match

### Step 3: Build the duplicate detection set
- [x] Create a set comprehension from `earlier_claims`
- [x] For each claim, extract `vendor` and `expense_date`
- [x] Normalize the vendor name using the helper
- [x] Store tuples as `(normalized_vendor, expense_date)`
- [x] This set enables O(1) duplicate lookup

### Step 4: Parse the expense date
- [x] Parse `claim["expense_date"]` from "YYYY-MM-DD" string to `datetime.date`
- [x] Use `datetime.strptime(claim["expense_date"], "%Y-%m-%d").date()`
- [x] Store in a variable for reuse in checks and duplicate lookup

### Step 5: Check FIN-001 (meal limit)
- [x] Get the employee's grade from `claim["grade"]`
- [x] Look up the limit in `rules["meal_limit"]` dict
- [x] If grade not in dict or grade is empty, mark as failed (no known limit)
- [x] Compare `claim["amount"]` against the limit (<=)
- [x] Create check dict: `{"rule_id": "FIN-001", "name": "Meal limit for grade", "checked": "<amount> against limit <limit> for grade <grade>", "passed": <bool>}`
- [x] Format amounts as rupees in the "checked" string for readability

### Step 6: Check FIN-003 (deadline)
- [x] Calculate age: `(today - parsed_expense_date).days`
- [x] Get max_age_days from `rules["max_age_days"]`
- [x] Check if age <= max_age_days
- [x] Create check dict: `{"rule_id": "FIN-003", "name": "Within deadline", "checked": "<age> days old, deadline is <max_age_days> days", "passed": <bool>}`

### Step 7: Check FIN-008 (duplicate)
- [x] Normalize the current claim's vendor
- [x] Look up `(normalized_vendor, parsed_expense_date)` in the duplicate set
- [x] If found, it's a duplicate (failed)
- [x] Create check dict: `{"rule_id": "FIN-008", "name": "Not a duplicate", "checked": "vendor '<vendor>' on <date>", "passed": <bool>}`

### Step 8: Determine decision and decided_by
- [x] Check if FIN-008 failed (duplicate): return `{"decision": "refused", "decided_by": "FIN-008", "checks": [...]}`
- [x] Else check if FIN-003 failed (deadline): return `{"decision": "refused", "decided_by": "FIN-003", "checks": [...]}`
- [x] Else check if any check failed: return `{"decision": "manager_review", "decided_by": "", "checks": [...]}`
- [x] Else all passed: return `{"decision": "approved", "decided_by": "AUTO-001", "checks": [...]}`
- [x] This implements the refusal priority: FIN-008 > FIN-003, and fail-safe to manager review

### Step 9: Return the result dict
- [x] Return dict with exactly three keys: `decision`, `decided_by`, `checks`
- [x] The `checks` list contains all three check dicts in order: FIN-001, FIN-003, FIN-008

## Testing steps (after code)

### Step 10: Run module 4 tests
- [x] Execute `uv run pytest tests/test_module4.py -v`
- [x] Verify all 11 tests pass
- [x] If failures, review the test assertions and fix the logic

### Step 11: Run all tests (regression)
- [x] Execute `uv run pytest`
- [x] Verify no earlier tests broke

### Step 12: End-to-end test with RC-14
- [x] Execute `uv run ask.py --receipt receipts/RC-14.png --as E012`
- [x] Execute `uv run ask.py "Yes, file it" --as E012`
- [x] Verify output includes "Approved automatically (AUTO-001)"

### Step 13: Run code quality checks
- [x] Execute `uv run check.py`
- [x] Verify all checks pass
- [x] Fix any linting, type, or formatting issues

### Step 14: Write test report
- [x] Document the real output from each test command
- [x] Quote the actual summary lines and pass/fail counts
- [x] No invented or remembered output
