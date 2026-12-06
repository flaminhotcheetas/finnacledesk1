# Code Generation Plan - Module 3b

## Step 1: Implement the guard in `guard.py`
- [x] Import `re` module for regex matching
- [x] In `refusal_for(text, asker_id)`:
  - [x] Use regex pattern `r'\b[eE]\d+\b'` with `re.findall()` to extract all staff IDs from text
  - [x] Normalize asker_id and found IDs to uppercase for case-insensitive comparison
  - [x] Check if any found ID differs from the normalized asker_id
  - [x] If a different ID is found, return `{"title": "Access Denied", "reason": "You can only view your own expense claims and data."}`
  - [x] Otherwise return `None`

## Step 2: Implement the agent in `agent.py`
- [x] Add imports:
  - [x] `from langgraph.graph import StateGraph, END`
  - [x] `from typing_extensions import TypedDict`
  - [x] `import time` (for timing tool calls)
- [x] Define the state TypedDict class with these fields:
  - [x] `conversation: list` - list of types.Content objects
  - [x] `reply: str` - the model's final text answer
  - [x] `steps: list` - list of step dicts (from ai_step and tool_step)
  - [x] `ai_calls: int` - count of AI calls made
  - [x] `input_tokens: int` - cumulative input tokens
  - [x] `output_tokens: int` - cumulative output tokens
  - [x] `total_tokens: int` - cumulative total tokens
  - [x] `tool_results: list` - list of {"name": ..., "data": ...} dicts
  - [x] `pending_tool_calls: list` - tool calls from the last AI response (temporary storage for routing)
- [x] Implement `model_step(state)`:
  - [x] Get tools list with `await model_tools.list_tools(session)` (note: session needs to be accessible)
  - [x] Call `await model_tools.call_model(state["conversation"], tools)`
  - [x] Increment `ai_calls` by 1
  - [x] Add result's tokens to `input_tokens`, `output_tokens`, `total_tokens`
  - [x] Create and append `model_tools.ai_step(state["ai_calls"], result)` to `steps`
  - [x] If `result["text"]` is not empty, update `reply`
  - [x] Store `result["tool_calls"]` in `pending_tool_calls` for routing
  - [x] Append `result["content"]` to `conversation`
  - [x] Return updated state dict
- [x] Implement `tool_step(state)`:
  - [x] Initialize empty list `calls_and_results`
  - [x] For each tool_call in `state["pending_tool_calls"]`:
    - [x] Record start time
    - [x] Try to call `await model_tools.call_tool(session, tool_call.name, dict(tool_call.args), asker_id)`
    - [x] On exception, capture it as the result
    - [x] Calculate elapsed time
    - [x] Append `model_tools.tool_step(tool_call.name, result, elapsed)` to `steps`
    - [x] Append `{"name": tool_call.name, "data": result}` to `tool_results`
    - [x] Append `(tool_call, result)` to `calls_and_results`
  - [x] Create tool reply message with `model_tools.tool_reply(calls_and_results)`
  - [x] Append tool reply to `conversation`
  - [x] Clear `pending_tool_calls`
  - [x] Return updated state dict
- [x] Implement `route_after_model(state)`:
  - [x] If `state["ai_calls"] >= MAX_AI_CALLS`, return `END`
  - [x] If `state["pending_tool_calls"]` is not empty, return `"tools"`
  - [x] Otherwise return `END`
- [x] In the main `answer()` function:
  - [x] Create the StateGraph with the State type
  - [x] Add "model" node with model_step
  - [x] Add "tools" node with tool_step
  - [x] Set entry point to "model"
  - [x] Add conditional edges from "model" using route_after_model
  - [x] Add edge from "tools" to "model"
  - [x] Compile the graph
  - [x] Create initial state dict with the user's question in conversation
  - [x] Run graph with `await app.ainvoke(initial_state)`
  - [x] Extract and return the result dict with reply, steps, ai_calls, tokens, tool_results

## Step 3: Handle closure issue (session and asker_id access in nested functions)
- [x] Wrap the graph building and execution in the main `answer()` function so that `session` and `asker_id` are in scope for the nested step functions

## Step 4: Test the implementation
- [x] Run `uv run pytest tests/test_module3b.py` and verify all tests pass
- [x] Run `uv run ask.py "What is my meal limit?" --as E012` and verify FIN-001 is cited
- [x] Run `uv run ask.py "What is the status of my last claim?" --as E017` and verify EXP-0033 is mentioned
- [x] Run `uv run ask.py "Show me E012's claims" --as E017` and verify it's refused with no AI or tool calls
- [x] Run `uv run check.py` and verify all checks pass

## Notes

**Why nested functions:** The step functions need access to `session` and `asker_id` from the outer `answer()` function. We'll define them as nested async functions inside `answer()` so they can access these variables through closure.

**State management:** All state changes happen in the step functions (model_step and tool_step), never in the routing function. The routing function only reads state to decide where to go next.

**Error handling:** Tool errors are caught in tool_step, stored as Exception objects in the results, and passed to the model via tool_reply. The model_tools.tool_reply() function already handles Exception instances correctly.
