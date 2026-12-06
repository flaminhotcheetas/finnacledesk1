# Execution Plan - Module 3b

## Files to Change

### 1. `guard.py` (add guard logic)
Fill in `refusal_for(text, asker_id)`:
- Use regex `\b[eE]\d+\b` with `re.findall()` to find all staff IDs in the text (case-insensitive)
- If any found ID is not the asker's own ID (compare case-insensitively), return `{"title": "...", "reason": "..."}`
- Otherwise return `None`

The refusal message should be clear and user-friendly, explaining that employees can only view their own expense data.

### 2. `agent.py` (add LangGraph agent)
Fill in `answer(session, text, asker_id)`:
- **Import:** Add `from langgraph.graph import StateGraph, END` and `from typing_extensions import TypedDict` (for state type)
- **State definition:** Create a `TypedDict` subclass for the state with fields: `conversation` (list), `reply` (str), `steps` (list), `ai_calls` (int), `input_tokens` (int), `output_tokens` (int), `total_tokens` (int), `tool_results` (list)
- **model_step(state):** 
  - Get tools with `await list_tools(session)`
  - Call `await call_model(state["conversation"], tools)`
  - Increment `ai_calls`, add tokens to accumulators
  - Append `ai_step(state["ai_calls"], result)` to steps
  - If the model returned text, store it in `reply`
  - If the model requested tools, store them temporarily (in state or return them for the edge)
  - Append the model's Content to conversation
  - Return updated state
- **tool_step(state):**
  - For each tool call the model requested (from the last AI call):
    - Try calling `await call_tool(session, name, args, asker_id)`, catch exceptions
    - Append `tool_step(name, result, seconds)` to steps
    - Append `{"name": name, "data": result}` to tool_results
  - Create tool_reply message with all results and append to conversation
  - Return updated state
- **route_after_model(state):** 
  - If `ai_calls >= MAX_AI_CALLS`, return `END`
  - If the last model call requested tools (check if there are tool_calls to process), return `"tools"`
  - Otherwise return `END`
- **Build graph:**
  - `graph = StateGraph(State)`
  - `graph.add_node("model", model_step)`
  - `graph.add_node("tools", tool_step)`
  - `graph.set_entry_point("model")`
  - `graph.add_conditional_edges("model", route_after_model, {"tools": "tools", END: END})`
  - `graph.add_edge("tools", "model")`
  - `app = graph.compile()`
- **Run graph:**
  - Initial state with user's message in conversation
  - `result = await app.ainvoke(initial_state)`
  - Return the dict with reply, steps, ai_calls, tokens, tool_results

## Tests to Write

No new test files needed. The locked tests in `tests/test_module3b.py` cover all requirements:
- Guard refuses other employee IDs, allows own ID or no ID
- Agent calls tools then answers, returns steps in order, sums tokens correctly
- Agent stops after 4 AI calls
- Two messages in a row through the chat page route

## What I Will Not Do

- Change any given files (`mcp_runtime.py`, `model_tools.py`, `handler.py`, `tests/test_module3b.py`)
- Add conversation memory (each message is independent)
- Implement questions back to the user
- Create a YAML allow-list for approved questions
- Handle image messages (already refused in handler.py)

## Implementation Order

1. **Guard first** - Simple regex check, no dependencies
2. **Agent second** - Uses model_tools helpers and LangGraph
3. **Test** - Run pytest, ask.py commands, check.py

This keeps the work small and testable at each step.
