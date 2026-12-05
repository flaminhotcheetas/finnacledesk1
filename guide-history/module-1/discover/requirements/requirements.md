# Requirements - Module 1: Gemini API Call

## Goal

Implement `call_gemini(message_text, system_instruction)` to send messages to Google's Gemini model and return the reply with accurate token counts for cost tracking in LangSmith.

## Functional Requirements

### FR1: Send message to Gemini and return the reply
The function creates a Gemini client using the API key from environment variables, sends the message text with the system instruction, and returns the model's reply as a string. If Gemini returns no text, the function returns an empty string `""`.

**Test:** `test_it_returns_the_answer()` sends "What is my meal limit?" and verifies the reply text is returned.

### FR2: Return real token counts from Gemini's response
The function reads three counts from the response's `usage_metadata`: `prompt_token_count` (input), `candidates_token_count` (output), and `total_token_count`. These are returned in a dict with keys `input_tokens`, `output_tokens`, `total_tokens`. The function never estimates or invents these numbers—they must come directly from Gemini's response.

**Test:** `test_it_returns_the_real_token_counts()` verifies the returned `usage_metadata` dict contains the exact counts from the response object (12, 5, 17 in the fake client).

### FR3: Send the question and system instruction correctly
The function calls `client.models.generate_content()` with three parameters: `model=MODEL_NAME` (the predefined constant), `contents=message_text` (the user's question), and `config=types.GenerateContentConfig(system_instruction=system_instruction)`.

**Test:** `test_it_sends_the_question_and_the_instruction()` inspects the call arguments and verifies the model name, message text, and system instruction are passed correctly.

### FR4: Measure and return call duration
The function measures the total time from start to finish, including any retry waits, and returns it in seconds as a numeric value (int or float). This tells us the real wait time the employee experienced.

**Test:** `test_it_reports_how_long_the_call_took()` verifies `duration` is a number >= 0.

### FR5: Retry failed calls up to 3 attempts
If `generate_content()` raises any exception, the function waits a short time and tries again. It makes at most 3 attempts in all, with exponentially longer waits between them (tenacity's `wait_exponential(multiplier=1, min=1, max=4)`). If the second or third attempt succeeds, the function returns normally.

**Test:** `test_a_failure_is_retried()` configures the fake client to fail once then succeed, and verifies two calls were made.

### FR6: Raise GeminiAPIError after 3 failed attempts
If all 3 attempts fail, the function raises `GeminiAPIError` with the message "Gemini API failed after 3 attempts". The handler catches this and shows the employee a friendly message.

**Test:** `test_it_gives_up_after_three_attempts()` configures the fake client to fail 5 times and verifies that exactly 3 calls are made and `GeminiAPIError` is raised.

## Guardrails

### G1: API key security
The API key is read from the `GEMINI_API_KEY` environment variable (loaded from `.env` by the existing `load_dotenv()` call at module level). The function never prints, logs, or writes the key to any file. The key check at Finish stage will verify no key appears in staged files.

**Enforcement:** Use `os.getenv("GEMINI_API_KEY")` to read the key. No logger or print statements that could expose it. The finish checklist includes running `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` to confirm no keys are staged.

### G2: LangSmith tracing integration
The existing `@traceable` decorator above `call_gemini()` must remain unchanged. It reads the `usage_metadata` dict from our return value to record tokens and cost in LangSmith. If we return the wrong dict structure or wrong key names, cost tracking breaks.

**Enforcement:** Return exactly `{"input_tokens": N, "output_tokens": N, "total_tokens": N}` as the `usage_metadata` value, matching the keys the decorator expects. The locked test `test_it_returns_the_real_token_counts()` verifies this.

### G3: No changes to given files
The module's scope is limited to filling in the body of `call_gemini()` in `gemini_client.py`. All other files (`handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, `tests/test_module1.py`) are given and must not be modified.

**Enforcement:** Code generation plan lists only `gemini_client.py`. Finish checklist verifies `git diff` shows changes only to that file (plus any optional extra test file we add).

## Test Strategy

**Unit tests** (`tests/test_module1.py`): Six tests use a fake Gemini client, so no API key is needed. They cover return values, retry logic, and call arguments. Run with `uv run pytest tests/test_module1.py`. All must pass.

**Integration test** (`uv run ask.py`): Send a real question to Gemini through the CLI. The output must include a reply and usage with real token counts > 0. This verifies the function works with the actual Gemini API.

**System validation** (`uv run check.py`): Seven checks verify the whole desk works, including that `call_gemini()` returns a reply and that all endpoints respond correctly. All checks must pass.

**Live API test** (optional): `test_live_gemini_answers()` is marked `@pytest.mark.live` and skipped by default. Run it with `RUN_LIVE=1 uv run pytest tests/test_module1.py -m live` to verify the real Gemini API responds.
