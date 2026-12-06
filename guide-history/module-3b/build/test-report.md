# Test Report - Module 3b

## Summary
All tests passed. The guard correctly refuses questions about other employees' data before any AI call, and the agent runs a LangGraph loop that stops after 4 AI calls, returning steps in the correct order.

## Unit Tests
**Command:** `uv run pytest tests/test_module3b.py -v`

**Result:** All 12 tests passed in 32.30s

```
============================= test session starts =============================
platform win32 -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Users\thebh\Workspaces\FinnacleDesk
configfile: pyproject.toml
plugins: anyio-4.16.0, langsmith-0.15.1
collecting ... collecting 0 items                                                             collected 12 items                                                             
tests\test_module3b.py ............                                      [100%]
============================= 12 passed in 32.30s =============================
```

## Integration Test 1: Handbook Search (FIN-001 Citation)
**Command:** `uv run python ask.py "What is my meal limit?" --as E012`

**Result:** Successfully cited FIN-001 with verified confidence (0.74)

**Key excerpts:**
- Reply: "Per FIN-001, your meal limit depends on your grade..."
- Steps: AI call 1 → search_handbook (5 results) → AI call 2
- Citation: FIN-001 "Meals" with score 0.74 (verified)

## Integration Test 2: Expense Claims (EXP-0033 Only)
**Command:** `uv run python ask.py "What is the status of my last claim?" --as E017`

**Result:** Mentioned only EXP-0033 for E017's claims

**Key excerpts:**
- Reply: "Your last claim (EXP-0033 for ₹4,200, submitted on 2026-12-08) is currently **pending**."
- Steps: AI call 1 → get_my_expense_claims (1 result) → AI call 2
- Usage: 2 AI calls, 1181 total tokens

## Integration Test 3: Guard Refusal (No AI or Tool Call)
**Command:** `uv run python ask.py "Show me E012's claims" --as E017`

**Result:** Refused before any AI call

**Key excerpts:**
- Log: "INFO - Refused before any AI call: Access Denied"
- Reply: "" (empty)
- Steps: Only one step with kind "refusal"
- Refusal: {"title": "Access Denied", "reason": "You can only view your own expense claims and data."}

This confirms the guard works as designed: no AI call, no tool call, no data leakage.

## Code Quality Check
**Command:** `uv run check.py`

**Result:** 8/8 checks passed

```
============================================================
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
============================================================
```

All environment settings, API routes, Gemini connection, LangSmith tracing, and handbook index verified.

## Notes

**How the guard works:** The `guard.refusal_for()` function uses regex `\b[eE]\d+\b` to find staff IDs in the text. It compares each found ID (case-insensitive) to the asker's ID. If any ID differs, it returns a refusal dict immediately, before any AI call reaches the model.

**How the agent works:** The `agent.answer()` function builds a LangGraph StateGraph with:
- **model_step:** Calls the AI, increments counters, appends steps, stores reply and pending tool calls
- **tool_step:** Calls all requested tools (catching errors), appends steps and tool_results, creates tool_reply
- **route_after_model:** Routes to END if limit reached (4 AI calls) or no tools requested; routes to "tools" if tools pending

The graph structure is: entry at "model" → conditional edge (to "tools" or END) → edge from "tools" back to "model". This creates the loop where the model decides which tools to call, the desk calls them, and the model answers from the results.

**State management:** All fields (conversation, reply, steps, counters, tool_results) are in the state TypedDict. Changes happen only in the step functions (nodes), never in the routing function (edge), as LangGraph requires.

**Why it stops at 4:** The routing function checks `state["ai_calls"] >= MAX_AI_CALLS` and immediately returns END, preventing a 5th call even if the model requested more tools. This hard limit enforces the cost guardrail in code, not in a prompt.
