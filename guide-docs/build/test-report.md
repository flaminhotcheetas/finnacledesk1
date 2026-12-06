# Test Report: Module 3a

**Date:** 2026-12-06T11:09:38Z

## Tests Run

### 1. Unit tests: `uv run pytest tests/test_module3a.py`
**Result:** ✓ All 7 tests passed

```
.......                                                                  [100%]
7 passed in 42.40s
```

**Tests verified:**
- `test_the_tool_exists` — Tool is registered in MCP server
- `test_an_employee_sees_only_their_own_claims` — E017 sees only EXP-0033
- `test_claims_come_newest_first` — E012's claims ordered by submitted_on descending
- `test_each_claim_has_the_described_fields` — All 8 required fields present
- `test_the_tool_takes_no_inputs` — Input schema has no properties
- `test_a_call_with_no_asker_is_refused` — Error when asker_id missing from metadata
- `test_an_unknown_employee_gets_no_claims` — E999 gets empty list

### 2. Manual tool check: `uv run tools_check.py --as E017`
**Result:** ✓ Shows only EXP-0033

```
Claims for E017: 1
[
  {
    "claim_id": "EXP-0033",
    "employee_id": "E017",
    "expense_date": "2026-12-07",
    "vendor": "The Bay Leaf",
    "category": "client_entertainment",
    "amount": "4200",
    "status": "pending",
    "decided_by": "",
    "submitted_on": "2026-12-08"
  }
]
```

**Verified:** E017 sees only their own claim, no other employee's data.

### 3. Manual tool check: `uv run tools_check.py --as E012`
**Result:** ✓ Shows EXP-0031 and EXP-0027 in correct order

```
Claims for E012: 2
[
  {
    "claim_id": "EXP-0031",
    "employee_id": "E012",
    "expense_date": "2026-12-02",
    "vendor": "Cafe Aroma",
    "category": "meal",
    "amount": "1840",
    "status": "approved",
    "decided_by": "AUTO-001",
    "submitted_on": "2026-12-02"
  },
  {
    "claim_id": "EXP-0027",
    "employee_id": "E012",
    "expense_date": "2026-11-20",
    "vendor": "Chai Point",
    "category": "meal",
    "amount": "420",
    "status": "approved",
    "decided_by": "AUTO-001",
    "submitted_on": "2026-11-21"
  }
]
```

**Verified:** E012 sees only their two claims, ordered newest first (EXP-0031 submitted 2026-12-02 before EXP-0027 submitted 2026-11-21).

### 4. System validation: `uv run check.py`
**Result:** ✓ All 8 checks passed

```
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

**Verified:** All system components working correctly.

## Summary

All tests pass. The `get_my_expense_claims` tool:
- Returns only the authenticated employee's claims (data privacy enforced)
- Sorts claims by submission date, newest first
- Includes all 8 required fields in correct format
- Takes no inputs (AI model cannot specify employee ID)
- Fails safely when asker is missing
- Logs to stderr only (MCP protocol safe)

**Implementation note:** One path correction was needed—the CSV is at project root `data/`, not `finnacle_mcp_server/data/`, so the path uses `Path(__file__).parent.parent / "data"`.
