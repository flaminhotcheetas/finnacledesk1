# Requirements: Module 4 - Claim decision in code

## Goal
Implement `decide_claim()` in `claim_rules.py` to approve, refuse, or escalate expense claims using three business rules executed in plain Python. The function must be pure (no AI calls, no file I/O, no database access, no system clock) so it can be tested easily and cannot be manipulated by malicious receipt text.

## Functional requirements

### FR-1: Check meal limit by employee grade (FIN-001)
The function checks if the claim amount is at or under the meal limit for the employee's grade. Grades 1, 2, and 3 have limits of ₹1500, ₹2000, and ₹2500 respectively (from `rules["meal_limit"]`). If the grade is not in the meal_limit dictionary or is an empty string, the claim goes to manager review because we have no limit to check against.

**Test:** `test_exactly_at_the_meal_limit_passes`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_the_limit_depends_on_the_grade`, `test_no_known_limit_for_the_grade_goes_to_the_manager`

### FR-2: Check the 30-day deadline (FIN-003)
The function calculates how many calendar days old the expense is by subtracting `expense_date` (parsed from string "YYYY-MM-DD" to `datetime.date`) from `today`. An expense 30 days old or less passes; 31 days or older is refused with decided_by "FIN-003". Dates are always compared as `datetime.date` objects, never as strings.

**Test:** `test_thirty_days_old_passes`, `test_thirty_one_days_old_is_refused_by_fin_003`

### FR-3: Check for duplicates (FIN-008)
The function builds a set of `(normalized_vendor, expense_date)` tuples from `earlier_claims` once at the start. For each tuple, the vendor name is normalized: convert to lowercase, strip leading/trailing spaces, and collapse multiple consecutive spaces into one. The current claim's vendor is normalized the same way. If the pair `(normalized_vendor, expense_date)` exists in the set, the claim is refused with decided_by "FIN-008". This approach makes each duplicate check a single O(1) lookup.

**Test:** `test_a_duplicate_is_refused_by_fin_008`, `test_same_vendor_on_another_day_is_not_a_duplicate`

### FR-4: Return the correct decision and decided_by
The function returns a dict with three keys: `decision`, `decided_by`, and `checks`. The logic is:
- If a duplicate (FIN-008): `decision="refused"`, `decided_by="FIN-008"`
- Else if past deadline (FIN-003): `decision="refused"`, `decided_by="FIN-003"`
- Else if any rule fails (over limit or no known limit): `decision="manager_review"`, `decided_by=""`
- Else all three rules pass: `decision="approved"`, `decided_by="AUTO-001"`

Refusal priority: duplicates win over deadline, as shown in `test_a_duplicate_wins_over_the_deadline`.

**Test:** `test_a_claim_that_passes_all_three_rules_is_approved`, `test_a_duplicate_wins_over_the_deadline`

### FR-5: Record all checks with what was compared
The `checks` list always contains exactly three entries, one for each rule (FIN-001, FIN-003, FIN-008), in that order. Each check is a dict with:
- `rule_id`: the rule identifier (e.g., "FIN-001")
- `name`: a short description (e.g., "Meal limit for grade")
- `checked`: a human-readable string showing what was compared (e.g., "₹2600 against limit ₹2500 for grade 3")
- `passed`: boolean

All checks are recorded even if one fails, so reviewers can see the full picture.

**Test:** `test_each_check_says_what_was_compared`

## Guardrails

### G-1: Pure function - no external dependencies
`decide_claim()` must not call any AI model, read or write files, access a database, or read the system clock. Everything it needs arrives as arguments. This ensures the function:
1. Can be tested with simple unit tests (no mocks, no test database, no API key)
2. Cannot be influenced by malicious instructions in receipt text (the AI never sees the decision logic)
3. Produces deterministic results (same inputs always give the same output)

**Enforcement:** Code review (the function body must not import or call anything beyond datetime.date parsing and standard Python data structures). The locked tests verify this by calling the function directly with no setup.

### G-2: Fail-safe to manager review
Anything not explicitly approved goes to manager review, never to automatic approval. This includes: amount over the meal limit, employee grade not in the meal_limit dictionary, empty grade string, or any unexpected condition. The only path to `decision="approved"` is when all three rules pass.

**Enforcement:** Code logic (the approval branch is guarded by all three checks passing). Tests verify edge cases like `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval` and `test_no_known_limit_for_the_grade_goes_to_the_manager`.

### G-3: Date comparison safety
Dates must be compared as `datetime.date` objects, not as strings. String comparison would give wrong results (e.g., "2026-12-01" < "2026-11-30" alphabetically is false). Parsing expense_date from "YYYY-MM-DD" string to date and subtracting from `today` gives the exact calendar day age.

**Enforcement:** Code uses `datetime.datetime.strptime(expense_date, "%Y-%m-%d").date()` and `(today - parsed_date).days` for the age calculation.

## How requirements will be tested

1. **Locked tests pass:** `uv run pytest tests/test_module4.py` must show all 11 tests passed.
2. **Earlier modules still work:** `uv run pytest` passes every test from modules 1-3.
3. **End-to-end check:** Filing RC-14.png as E012 results in "Approved automatically (AUTO-001)".
4. **Code quality:** `uv run check.py` passes (linting, type hints, formatting).
5. **Manual review:** The checklist items all show PASS with real quoted output.
