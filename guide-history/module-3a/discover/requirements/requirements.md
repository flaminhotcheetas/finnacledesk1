# Requirements: Module 3a — The Claims Tool

## Goal
Add a `get_my_expense_claims` tool to the MCP server that returns an employee's own expense claims, newest first. The tool enforces data privacy: an employee sees only their own claims, never another employee's data, because the tool learns who is asking from the system (the request metadata), not from the AI model.

## Functional Requirements

### FR1: Return only the asker's claims
The tool returns all expense claims for the employee whose ID is in `ctx.request_context.meta.asker_id`, filtered from `data/expense_claims.csv`. An employee with no claims gets an empty list `[]`.

**Test:** `test_an_employee_sees_only_their_own_claims` verifies that E017 sees only EXP-0033. `test_an_unknown_employee_gets_no_claims` verifies that E999 gets `[]`.

### FR2: Return claims newest first
Claims are sorted by `submitted_on` date in descending order (most recent first).

**Test:** `test_claims_come_newest_first` verifies that E012's claims come in order EXP-0031 (submitted 2026-12-02) before EXP-0027 (submitted 2026-11-21).

### FR3: Return all required fields
Each claim in the JSON list has these 8 fields: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `submitted_on`. Dates are in YYYY-MM-DD format. Amounts are in rupees (integer).

**Test:** `test_each_claim_has_the_described_fields` checks all 8 fields are present and `expense_date` is formatted correctly.

### FR4: The tool has no inputs
The tool accepts no arguments at all. A Pydantic model with no fields enforces this, so the AI model cannot specify an employee ID in the tool call.

**Test:** `test_the_tool_takes_no_inputs` verifies the tool's input schema has no properties.

### FR5: The tool description guides the AI model
The tool's docstring states what it returns, each field and its format, and that it takes no input. This description is what the AI model sees when deciding whether to call the tool.

**Test:** Manual review of the docstring against this requirement.

## Guardrails

### G1: Asker must come from request metadata
The tool reads `asker_id` with `getattr(ctx.request_context.meta, "asker_id", None)`. The metadata is an object, not a dictionary. If `asker_id` is `None` or missing, the tool raises a `ValueError` with the message "Missing asker information".

**Why this matters:** A finance system must never let an employee see another's private data. By reading the asker from system metadata (which the desk's backend sets), not from the model's arguments (which could be manipulated or confused), we enforce that the tool always knows who is really asking.

**Test:** `test_a_call_with_no_asker_is_refused` verifies that a call with no asker in `_meta` fails with an error containing "asker".

### G2: No logging to standard output
The MCP server uses standard output for its protocol with the desk. Any `print()` or log to stdout breaks the connection. All logging goes to standard error only, using `logger.info()` or similar.

**Test:** Manual inspection of the code (no print statements). The MCP runtime would fail to connect if stdout were polluted.

## How Requirements Are Tested

| Requirement | Test |
|-------------|------|
| FR1: Return only asker's claims | `test_an_employee_sees_only_their_own_claims`, `test_an_unknown_employee_gets_no_claims` |
| FR2: Newest first | `test_claims_come_newest_first` |
| FR3: All required fields | `test_each_claim_has_the_described_fields` |
| FR4: No inputs | `test_the_tool_takes_no_inputs` |
| FR5: Tool description | Manual review of docstring |
| G1: Asker from metadata | `test_a_call_with_no_asker_is_refused` |
| G2: No stdout logging | Manual code inspection, MCP connection test |

Success criteria: All tests in `tests/test_module3a.py` pass, `tools_check.py` shows correct claims for E017 and E012, and `check.py` passes.
