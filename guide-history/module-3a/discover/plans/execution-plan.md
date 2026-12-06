# Execution Plan: Module 3a

## Files to Add or Change

### Change: `finnacle_mcp_server/server.py`
Add the `get_my_expense_claims` tool after the existing `search_handbook` tool (after the comment "Module 3a: add the get_my_expense_claims tool below this line").

**What it will do:**
1. Define an empty Pydantic input model `GetMyExpenseClaimsInput(BaseModel)` with no fields—this enforces that the tool takes no arguments
2. Define the tool function `get_my_expense_claims(ctx: Context) -> str` decorated with `@mcp.tool()`
3. Write a detailed docstring for the AI model describing what the tool returns and its format
4. Inside the function:
   - Read the asker ID from `ctx.request_context.meta.asker_id` using `getattr()`
   - If no asker, raise `ValueError("Missing asker information")`
   - Log the call with `logger.info("get_my_expense_claims called by %s", asker_id)`
   - Read and parse `data/expense_claims.csv`
   - Filter for rows where `employee_id` matches the asker
   - Sort by `submitted_on` descending (newest first)
   - Return as JSON string

**Why only this file:** The MCP server is the only place tools are defined. The runtime (`mcp_runtime.py`) and tests are already set up to call tools, so no changes are needed there.

## Tests to Write

No new test files. The locked test file `tests/test_module3a.py` already has all the tests needed:
- Tool exists
- Returns only the asker's claims
- Returns claims newest first
- Each claim has all required fields
- Tool takes no inputs
- Call without asker is refused
- Unknown employee gets empty list

I will run these tests to verify the implementation.

## Tests to Run

1. **Unit tests:** `uv run pytest tests/test_module3a.py` — all 7 tests must pass
2. **Manual tool check as E017:** `uv run tools_check.py --as E017` — should show only EXP-0033
3. **Manual tool check as E012:** `uv run tools_check.py --as E012` — should show EXP-0031 and EXP-0027 in that order
4. **System validation:** `uv run check.py` — all checks must pass

## What I Will Not Do

- **Not changing** `mcp_runtime.py`: it already passes `asker_id` in the metadata correctly
- **Not changing** the test file `tests/test_module3a.py`: it's locked
- **Not changing** the CSV data files: they are given
- **Not adding** CSV validation, error handling for malformed files, or pagination: the requirements state the CSV structure is stable and controlled
- **Not creating** any helper modules or refactoring existing code: this module adds one tool only

## Order of Work

1. Read `data/expense_claims.csv` to confirm its structure
2. Write the empty Pydantic input model
3. Write the tool function with its docstring
4. Implement the CSV reading and filtering logic
5. Run the tests and verify all success criteria

This is one unit of work: add one tool function to one file.
