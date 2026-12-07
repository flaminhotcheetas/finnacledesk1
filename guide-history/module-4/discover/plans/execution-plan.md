# Execution plan: Module 4

## Files to change

### 1. `claim_rules.py`
**What:** Replace the `raise NotImplementedError` in `decide_claim()` with the implementation.

**Why:** This is the only application code file that changes for this module. The function signature and docstring are already correct; we're filling in the body.

**Changes:**
- Parse `expense_date` string to `datetime.date`
- Build a set of `(normalized_vendor, date)` tuples from `earlier_claims` for O(1) duplicate lookup
- Check FIN-001: meal limit for the employee's grade
- Check FIN-003: expense age in days, refuse if > 30
- Check FIN-008: duplicate lookup in the set
- Build the three check dicts with rule_id, name, checked, and passed
- Determine decision and decided_by based on which checks passed
- Return `{"decision": ..., "decided_by": ..., "checks": [...]}`

## Tests to run

### 1. Module 4 locked tests
**Command:** `uv run pytest tests/test_module4.py`

**Expected:** All 11 tests pass. These cover the three rules, edge cases (exactly at limit, 30 vs 31 days, duplicates), grade handling, and check descriptions.

### 2. All earlier tests
**Command:** `uv run pytest`

**Expected:** Every test from modules 1-3 still passes. No regression.

### 3. End-to-end with RC-14
**Commands:** 
1. `uv run ask.py --receipt receipts/RC-14.png --as E012`
2. `uv run ask.py "Yes, file it" --as E012`

**Expected:** Second command outputs "Approved automatically (AUTO-001)". This verifies the full flow through receipt reading, our decision logic, and claim_decision.py's guardrails.

### 4. Code quality
**Command:** `uv run check.py`

**Expected:** All lines pass (linting, type checking, formatting).

## What we will NOT do

1. **Not changing given files:** `claim_decision.py`, `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`, and `tests/test_module4.py` are given and locked.

2. **Not adding features:** No new rules, no configuration system, no logging. Just the three rules as specified.

3. **Not adding complexity:** No caching, no optimization beyond the O(1) duplicate set lookup, no extra validation. The function is straightforward business logic.

4. **Not testing through the web UI yet:** The end-to-end check uses `ask.py` (CLI) and verifies the route through code. The student will test through the actual chat page as part of their done checks.

## Work breakdown

This is one small unit of work:
1. Implement `decide_claim()` in `claim_rules.py` (~60 lines of code)
2. Run all four test commands and verify results
3. Fix any failures, re-test

Estimated time: 15-20 minutes of coding + testing.
