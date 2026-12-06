# Code Generation Plan: Module 3a

## File: `finnacle_mcp_server/server.py`

### Step 1: Define the empty input model
- [x] Add `GetMyExpenseClaimsInput(BaseModel)` class with `pass` (no fields)
- [x] Add a docstring explaining this enforces zero inputs

**Why:** A Pydantic model with no fields makes the tool's input schema empty, so the AI model has no way to pass an employee ID as an argument. This is the technical enforcement of the security requirement.

### Step 2: Define the tool function signature and decorator
- [x] Add `@mcp.tool()` decorator
- [x] Define `get_my_expense_claims(ctx: Context) -> str`
- [x] Add type annotation for `Context` import (already imported)

**Why:** The `@mcp.tool()` decorator registers the function as an MCP tool. The function takes only `ctx` (the request context) and returns a JSON string.

### Step 3: Write the tool's docstring
- [x] Write a docstring that describes:
  - What the tool does (returns the asker's expense claims)
  - That it takes no input
  - What it returns: a JSON list of claims
  - Each field name and format: `claim_id` (string), `employee_id` (string), `expense_date` (YYYY-MM-DD), `vendor` (string), `category` (string), `amount` (rupees, integer), `status` (string), `submitted_on` (YYYY-MM-DD)
  - That claims are sorted newest first by submission date

**Why:** The AI model reads this docstring to decide when to call the tool and what to expect. Clear field descriptions help the model interpret the results correctly in its answer to the user.

### Step 4: Read the asker ID from metadata
- [x] Use `asker_id = getattr(ctx.request_context.meta, "asker_id", None)` to safely read the metadata attribute
- [x] Add check: `if not asker_id: raise ValueError("Missing asker information")`

**Why:** `ctx.request_context.meta` is an object (not a dict), so we use `getattr()` with a default. If the asker is missing, we fail immediately with a clear error. This enforces that every call must have an authenticated asker.

### Step 5: Log the call
- [x] Add `logger.info("get_my_expense_claims called by %s", asker_id)`

**Why:** Provides an audit trail showing who called the tool. Logs go to stderr automatically via the logger, not stdout.

### Step 6: Read and parse the CSV file
- [x] Import `csv` module at the top of the file (Python standard library)
- [x] Import `Path` from `pathlib` (already imported for other uses)
- [x] Open `data/expense_claims.csv` using `Path(__file__).parent / "data" / "expense_claims.csv"`
- [x] Use `csv.DictReader` to parse rows as dictionaries with field names from the header

**Why:** `DictReader` automatically uses the CSV headers as keys, so each row becomes a dict like `{"claim_id": "EXP-0033", "employee_id": "E017", ...}`. Using `Path(__file__).parent` makes the path relative to the server module, which works regardless of where the server process starts.

### Step 7: Filter for the asker's claims
- [x] Read all rows into a list: `claims = list(reader)`
- [x] Filter: `my_claims = [c for c in claims if c["employee_id"] == asker_id]`

**Why:** This ensures the tool returns only the claims belonging to the authenticated employee. An unknown employee ID results in an empty list, which is the correct behavior per FR1.

### Step 8: Sort by submitted_on descending
- [x] Sort: `my_claims.sort(key=lambda c: c["submitted_on"], reverse=True)`

**Why:** `reverse=True` puts the newest (latest date string) first. The CSV dates are YYYY-MM-DD, so string sorting works correctly (lexicographic order matches chronological order for ISO dates).

### Step 9: Return as JSON
- [x] Return `json.dumps(my_claims, ensure_ascii=False)`
- [x] Use `ensure_ascii=False` to allow non-ASCII characters in vendor names (matches the pattern in `search_handbook`)

**Why:** The MCP protocol expects tool results as strings. `json.dumps()` converts the list of dictionaries to a JSON string.

### Step 10: Verify no print statements
- [x] Review the entire function to confirm no `print()` calls exist
- [x] Confirm all logging uses `logger.info()` or similar

**Why:** Any output to stdout breaks the MCP connection protocol.

## Verification Steps (after code is written)
1. Run `uv run pytest tests/test_module3a.py` — expect all 7 tests to pass
2. Run `uv run tools_check.py --as E017` — expect EXP-0033 only
3. Run `uv run tools_check.py --as E012` — expect EXP-0031, EXP-0027 in that order
4. Run `uv run check.py` — expect all PASS
