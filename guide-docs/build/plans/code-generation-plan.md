# Code Generation Plan - Module 1: Gemini API Call

## Implementation Steps

### Step 1: Add the retry decorator
- [x] Import the retry decorator and configuration from tenacity (already imported at module level)
- [x] Add `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))` above the function body
- [x] Place this decorator **below** the existing `@traceable` decorator so retries happen inside the traced call

**Why:** The retry decorator automatically handles exceptions by waiting and trying again. Placing it below `@traceable` means LangSmith sees the final successful call, not each retry attempt.

### Step 2: Capture start time for duration measurement
- [x] At the very start of the function, capture the current time with `time.time()`
- [x] Store it in a variable like `start_time`

**Why:** We need to measure total duration including all retries and waits, so we capture the time before any work begins.

### Step 3: Create the Gemini client
- [x] Call `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))` to create a client
- [x] Store it in a variable like `client`

**Why:** The client object gives us access to `client.models.generate_content()`. We pass the API key from the environment variable (already loaded by `load_dotenv()` at module level).

### Step 4: Call generate_content with the required parameters
- [x] Call `client.models.generate_content()` with:
  - `model=MODEL_NAME` (the predefined constant "gemini-3.5-flash-lite")
  - `contents=message_text` (the user's question)
  - `config=types.GenerateContentConfig(system_instruction=system_instruction)` (the desk's persona)
- [x] Store the result in a variable like `response`

**Why:** This is the actual API call to Gemini. The three parameters tell Gemini which model to use, what the user asked, and how to behave (the system instruction).

### Step 5: Extract reply text from the response
- [x] Read `response.text` to get the reply string
- [x] If it's None or missing, use an empty string `""` as a fallback
- [x] Store it in a variable like `reply_text`

**Why:** The docstring says the reply can be `""` if there is none. Using `getattr(response, "text", "")` or a similar pattern handles missing or None text safely.

### Step 6: Extract token counts from usage_metadata
- [x] Read `response.usage_metadata.prompt_token_count` for input tokens
- [x] Read `response.usage_metadata.candidates_token_count` for output tokens
- [x] Read `response.usage_metadata.total_token_count` for total tokens
- [x] Build a dict: `{"input_tokens": ..., "output_tokens": ..., "total_tokens": ...}`
- [x] Store it in a variable like `usage_metadata`

**Why:** These are the real token counts from Gemini that LangSmith uses to calculate cost. We must use these exact field names (`input_tokens`, `output_tokens`, `total_tokens`) because the `@traceable` decorator and the tests expect them.

### Step 7: Calculate duration
- [x] Capture the current time again with `time.time()`
- [x] Subtract `start_time` to get the elapsed seconds
- [x] Store it in a variable like `duration`

**Why:** This gives us the total wall-clock time including the API call and any retry waits. The tests verify this is a number >= 0.

### Step 8: Return the result dict
- [x] Return a dict with three keys:
  - `"reply": reply_text`
  - `"usage_metadata": usage_metadata`
  - `"duration": duration`

**Why:** This is the contract defined by the docstring and verified by the tests. The handler expects exactly these three keys.

### Step 9: Handle complete failure after retries
- [x] The `@retry` decorator will raise the last exception if all 3 attempts fail
- [x] Catch any exception at the function level (or let tenacity handle it)
- [x] Raise `GeminiAPIError("Gemini API failed after 3 attempts")` from the original exception

**Why:** The retry decorator will give up after 3 attempts and raise the last exception it saw. We catch this and convert it to `GeminiAPIError` with our standard message. The handler catches this and shows a friendly message to the employee.

**Note on implementation:** With tenacity's `@retry` decorator, we have two options:
- Let the decorator re-raise the last exception, then wrap the whole function call in a try/except at the handler level
- Or, use tenacity's `retry_error_callback` to convert exceptions to `GeminiAPIError`

The simpler approach: wrap the actual API call logic inside a try/except that catches any exception and raises `GeminiAPIError`. The `@retry` decorator will retry the function, and if all retries fail, the exception propagates to the handler.

## Expected Code Structure

```python
@traceable(...)
@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))
def call_gemini(message_text: str, system_instruction: str) -> dict:
    start_time = time.time()
    
    try:
        client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=message_text,
            config=types.GenerateContentConfig(system_instruction=system_instruction)
        )
        
        reply_text = getattr(response, "text", "") or ""
        
        usage_metadata = {
            "input_tokens": response.usage_metadata.prompt_token_count,
            "output_tokens": response.usage_metadata.candidates_token_count,
            "total_tokens": response.usage_metadata.total_token_count
        }
        
        duration = time.time() - start_time
        
        return {
            "reply": reply_text,
            "usage_metadata": usage_metadata,
            "duration": duration
        }
    except Exception as e:
        # If this is the last retry, tenacity will propagate this
        # Convert to GeminiAPIError for consistency
        raise GeminiAPIError("Gemini API failed after 3 attempts") from e
```

## Verification After Each Step

We won't run tests after each step (too slow), but after completing all steps we'll verify:
1. Unit tests pass: `uv run pytest tests/test_module1.py`
2. CLI tool works: `uv run ask.py "What is FinnacleDesk?" --as E012`
3. Full system check: `uv run check.py`
