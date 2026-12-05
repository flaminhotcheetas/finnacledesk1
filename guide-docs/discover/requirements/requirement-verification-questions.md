# Requirement Verification Questions - Module 1

## Question 1: What exceptions should trigger a retry?

The tests show `RuntimeError("503 The model is overloaded")` being retried. Should we retry on:

A. Any exception raised by `generate_content()` (network errors, rate limits, server errors)  
B. Only specific error codes (503, 429, 500-level errors)  
C. Only `RuntimeError` exceptions  
D. Other (please describe)

**Recommended:** A - Any exception, because Gemini can fail for many reasons (network hiccups, temporary overload, quota issues). Retrying any exception gives the most reliable service.

[Answer]:A

---

## Question 2: What should the error message say when all retries fail?

After 3 failed attempts, `call_gemini()` raises `GeminiAPIError`. What message should it contain?

A. "Gemini API failed after 3 attempts"  
B. "AI service unavailable after retries"  
C. The last exception's message (e.g., "503 The model is overloaded")  
D. Other (please describe)

**Recommended:** A - A clear, simple message that tells `handler.py` what happened. The handler already converts this into a friendly employee-facing message.

[Answer]:A

---

## Question 3: How should we handle an empty or missing reply from Gemini?

If Gemini returns a response object but no text (empty string or None), should we:

A. Return an empty string `""` as the reply (let the handler deal with it)  
B. Raise `GeminiAPIError` because we didn't get a usable answer  
C. Return a placeholder like "(no reply)"  
D. Other (please describe)

**Recommended:** A - Return `""`. The docstring already says `reply: the answer's text ("" if there is none)`, so the handler expects this and can decide what to tell the employee.

[Answer]:A

---

## Question 4: Should duration include retry waits?

The function returns `duration`: the time the call took. Should this:

A. Include the time spent waiting between retries (total wall-clock time)  
B. Only count the time spent in actual API calls, excluding waits  
C. Other (please describe)

**Recommended:** A - Total time including waits. This tells us the real cost to the employee: how long they waited for an answer.

[Answer]:A

---

## Assumptions

Based on the code I've read, I'm assuming:

1. **The `@traceable` decorator stays untouched** - LangSmith reads the `usage_metadata` dict we return to calculate cost, so we must return exactly `{"input_tokens": N, "output_tokens": N, "total_tokens": N}` with the counts from Gemini's response.

2. **We don't need to validate the API key** - If `GEMINI_API_KEY` is missing or invalid, the first call to Gemini will fail, which triggers our retry logic, and after 3 attempts we raise `GeminiAPIError`. That's good enough.

3. **The tests define the contract** - The locked test file shows exactly what the function signature must be and what the return dict keys must be named. We follow those names exactly: `reply`, `usage_metadata`, `duration`.

4. **The function is synchronous** - The existing code calls `call_gemini()` without `await`, so we're not using async/await here.

Do these assumptions match your understanding?

[Answer]:Yes
