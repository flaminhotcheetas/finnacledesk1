# Execution Plan - Module 1: Gemini API Call

## Files to Change

### 1. `gemini_client.py`
**What changes:** Fill in the body of `call_gemini(message_text, system_instruction)`.

**Why:** This is the only piece of application code we're building in this module. The function signature, imports, constants, and `@traceable` decorator are already in place. We add the implementation that:
- Creates a Gemini client with the API key from environment
- Calls `generate_content()` with the model name, message, and system instruction
- Extracts the reply text and token counts from the response
- Wraps the call in tenacity's retry decorator to handle failures
- Measures the total duration including retries
- Raises `GeminiAPIError` if all retries fail

**Lines affected:** Approximately lines 32-34 (replacing the `raise NotImplementedError`).

## Tests to Write

No new test files are required. The module provides complete test coverage in `tests/test_module1.py` (locked, do not modify):
- Six unit tests using a fake Gemini client
- One optional live test (runs only with `RUN_LIVE=1`)

If we want to add additional tests during development (for example, to verify edge cases we discover), we can create a new file like `tests/test_module1_extra.py`.

## Verification Steps

After implementation, we will verify the work by running:

1. **Unit tests:** `uv run pytest tests/test_module1.py` - All 6 tests must pass (live test skipped).

2. **CLI integration test:** `uv run ask.py "What is FinnacleDesk?" --as E012` - Must print a JSON response with a reply and usage showing real token counts > 0.

3. **Full system validation:** `uv run check.py` - All 7 checks must pass (environment settings, endpoints, Gemini API, LangSmith tracing, handler function).

4. **API endpoint test:** Use the chat page's route directly with a test client to verify POST /api/chat returns reply, steps, and usage.

## What We Will NOT Do

- **Not changing any other files:** The given files (`handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, `tests/test_module1.py`) remain unchanged.

- **Not adding error logging inside `call_gemini()`:** The module-level logger is already configured. If we need to log retry attempts or failures, we can use it, but we won't add verbose logging that could expose the API key.

- **Not validating input parameters:** The function signature and tests show that `message_text` and `system_instruction` are plain strings. We don't need to check for None, empty strings, or type validation—the caller (handler.py) ensures valid input.

- **Not handling rate limits specially:** Any exception triggers a retry, including rate limit errors. The exponential backoff (1-4 seconds) is enough for temporary issues. If the account genuinely hits quota, all 3 attempts will fail and we'll raise `GeminiAPIError`.

- **Not caching responses:** Each call to `call_gemini()` makes a fresh API call. Response caching is out of scope for this module.

## Implementation Order

1. Add the retry decorator with tenacity configuration (`@retry(stop=stop_after_attempt(3), wait=wait_exponential(...))`)
2. Inside the function, capture start time
3. Create the Gemini client
4. Call `generate_content()` with the required parameters
5. Extract reply text (handling None/empty)
6. Extract token counts from `usage_metadata`
7. Calculate duration
8. Return the dict with `reply`, `usage_metadata`, and `duration`
9. If any exception occurs after all retries, raise `GeminiAPIError`

This order follows the natural flow of the function and matches how the tests verify behavior.
