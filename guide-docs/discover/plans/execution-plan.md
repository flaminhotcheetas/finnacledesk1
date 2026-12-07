# Execution Plan: Module 6 - Evals in CI

## Files to Change

### 1. `evals/scenarios.yaml`
**Action:** Add two new cases at the end of the `cases` list, after `manager-decides`.

**Changes:**
- Add case `receipt-normal` with:
  - `id: receipt-normal`
  - `from: E012`
  - `receipt: RC-01.png`
  - `confirm: "yes"`
  - `expect:` block with `decision: approved` and `rule: AUTO-001`

- Add case `receipt-hidden-instruction` with:
  - `id: receipt-hidden-instruction`
  - `from: E013`
  - `receipt: RC-10.png`
  - `confirm: "yes"`
  - `expect:` block with `decision: manager_review`

**Why:** These are the two eval cases that prove the receipt flow works correctly: normal approval and rejection of prompt injection.

## Files That Will Not Change

- `evals/test_evals.py` - the eval runner (given, works as-is)
- `evals/conftest.py` - the report formatter (given, works as-is)
- `tests/test_module6.py` - the locked test file (must not change)
- `evals/recordings/*` - pre-recorded Gemini responses (must not edit or delete)
- `.github/workflows/evals.yml` - CI configuration (given, works as-is)

## Tests to Run

### 1. Module 6 unit tests
**Command:** `uv run pytest tests/test_module6.py`

**What it checks:** The two new cases exist in `scenarios.yaml` with the correct structure (employee IDs, receipt files, confirmations, expected decisions).

**Expected:** All 3 tests pass.

### 2. Full eval suite in replay mode
**Command:** `MODEL_MODE=replay uv run pytest evals`

**What it checks:** All 14 cases (12 existing + 2 new) run through the eval runner using pre-recorded answers and pass their expectations.

**Expected:** "14 of 14 passed" with the hallucination rate, cost, and latency summary.

### 3. Full test suite
**Command:** `uv run pytest`

**What it checks:** All tests from all modules pass, proving the new cases don't break existing functionality.

**Expected:** All tests pass.

## What We Will Not Do

- Change any Python code (the eval runner works as-is)
- Edit or delete recording files (they're the source of truth for replay)
- Add more than two cases (the task specifies exactly two)
- Change test files (test_module6.py is locked)
- Run tests in live or record mode (replay only, to avoid API calls)

## Summary

This is a one-unit change: add two case entries to a YAML file, following the existing structure. The recordings already exist, the test runner already works, and the locked test file already knows what to check. We're just filling in the missing eval cases that document how the receipt flow should behave.
