# Module 5: Execution Plan

## Files to Change

### 1. `links.py` - Implement the four security functions
**What changes:** Fill in the four empty function bodies.
**Order:** Implement in dependency order:
1. `sign()` - Base function that creates HMAC-SHA256 signatures
2. `make_token()` - Uses `sign()` to build complete tokens
3. `check_token()` - Uses `sign()` to validate tokens
4. `record_decision()` - Independent database function

**Why this order:** `sign()` is used by both `make_token()` and `check_token()`, so implement it first. Then `make_token()` and `check_token()` can be implemented in either order. `record_decision()` has no dependencies on the other functions.

## Tests to Write

No new test files needed. The module provides complete tests in `tests/test_module5.py` (locked - we don't change it).

**Test execution order:**
1. Run `uv run pytest tests/test_module5.py` - Validates the four functions directly
2. Run `uv run pytest` - Ensures earlier modules still work
3. Run `uv run approvals.py list` - Integration test: shows approval links
4. Run `uv run approvals.py decide "<link>"` - Integration test: exercises the full workflow
5. Run `uv run check.py` - Linter and code quality checks

## What We Will Not Do

**No changes to given files:** `approvals.py`, `approval_pages.py`, and `tests/test_module5.py` are complete and must not be modified.

**No web testing:** The module's success criteria use terminal commands (`approvals.py list` and `decide`), not the web interface. We won't test through `/manager` or `/approve` pages, though they will work since they call `approvals.py`.

**No new abstractions:** Each function is small and focused. We won't add helper functions, classes, or additional validation beyond what the requirements specify.

**No database schema changes:** The `claims` table already has the `status` and `decided_by` columns that `record_decision()` needs.

**No configuration or key management:** `approvals.py` already handles the secret key in `data/approval.key` and `.gitignore` already excludes it.

**No extra security features:** We implement exactly what the requirements specify (HMAC-SHA256, constant-time comparison, format validation, atomic UPDATE). No additional encryption, rate limiting, or audit logging.

## Summary

This is a one-unit module: implement four functions in one file. The existing tests define the exact contract. The integration test uses a waiting claim from Module 4 (RC-10 filed as E013), or we file it first if needed.
