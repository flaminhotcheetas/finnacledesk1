# Requirement Verification Questions - Module 3b

## Question 1: Staff ID pattern matching
The guard must refuse questions naming another employee's staff ID. Staff IDs follow the pattern E012 or e012 (case-insensitive, the letter E followed by digits).

**Should the guard match:**
- A. Only the exact pattern `E` + 3 digits (E012, e012)
- B. `E` + any number of digits (E12, E012, E0012)
- C. Any occurrence of E followed by digits in a word boundary
- **D. E + any digits with word boundaries to avoid false matches in words like "time012" ✓**

**Recommended:** D - Use word boundaries (`\b`) to match staff IDs like E012 or E017, case-insensitive, to avoid false positives in natural text while catching all valid IDs.

[Answer]:D

---

## Question 2: LangGraph state management
The agent uses LangGraph's StateGraph with nodes (steps) and edges (routing). State changes must happen only in nodes, not in edges.

**What should the state dict contain?**
- A. Only the conversation (list of Content objects)
- B. Conversation, plus counters and accumulators for steps, tokens, etc.
- **C. Conversation, plus all fields needed for the final return dict (reply, steps, ai_calls, tokens, tool_results) ✓**
- D. Only what LangGraph requires; compute the rest after the graph finishes

**Recommended:** C - Store conversation, reply text, steps list, counters (ai_calls), token accumulators, and tool_results in state so nodes can update them incrementally, making the final return simple.

[Answer]:C

---

## Question 3: Tool step behavior
When the model asks for multiple tools in one AI call (for example, both `search_handbook` and `get_my_expense_claims`), how should the tool step handle it?

- A. Call only the first tool
- **B. Call all requested tools in sequence, collect all results ✓**
- C. Call all tools in parallel (using asyncio.gather)
- D. The model won't ask for multiple tools; handle only one

**Recommended:** B - Call all requested tools in sequence (the simplest correct approach), store each result, and return them all in one tool_reply message to the model.

[Answer]:B

---

## Question 4: Stopping condition
The agent stops after at most 4 AI calls. What should happen if the model is still requesting tools at call 4?

- A. Make the 4th call and stop immediately (no tool calls)
- **B. Make the 4th call; if it asks for tools, call them, then stop without a 5th AI call ✓**
- C. Stop before the 4th call if it would request tools
- D. Return an error message

**Recommended:** B - Allow the 4th AI call and any tools it requests, but do not make a 5th AI call. Return empty reply ("") if no final answer was given, as the test expects.

[Answer]:A

---

## Question 5: Edge routing logic
The routing edge decides: go to the tool step, go back to the model, or end.

**When should the edge route to END?**
- A. When the model gives a text answer (no tool calls)
- **B. When the model gives a text answer OR when ai_calls >= MAX_AI_CALLS ✓**
- C. Only when ai_calls >= MAX_AI_CALLS
- D. When the model gives a text answer AND ai_calls >= MAX_AI_CALLS

**Recommended:** B - End if the model answered in text, or if the limit is reached (even if no answer yet). The test expects the agent to stop at 4 calls regardless.

[Answer]:B

---

## Question 6: Error handling in tool calls
If a tool call fails (raises an exception), what should the agent do?

- **A. Catch the exception, store it as the tool result, pass it to the model in tool_reply() ✓**
- B. Raise the exception and let handler.py catch it
- C. Return a generic error message immediately
- D. Retry the tool call once

**Recommended:** A - Catch tool errors, include them in the tool_reply as `model_tools.tool_reply()` already supports (it checks `isinstance(result, Exception)`), and let the model try to answer or report the issue.

[Answer]:A

---

## Assumptions

1. **Staff ID format:** Staff IDs in the system are always the letter `E` (case-insensitive) followed by digits (at least 2-3 digits based on examples E012, E017). The guard uses a regex with word boundaries to avoid false matches.

2. **LangGraph version:** We use `langgraph==1.2.16` as pinned. The API for StateGraph in this version uses `add_node`, `add_edge`, `add_conditional_edges`, and `compile()`.

3. **Conversation flow:** Each message is independent (no conversation memory in this module). The conversation list passed to the model starts fresh with the user's question.

4. **Tool results structure:** Each tool result is stored as `{"name": tool_name, "data": result}` for handler.py to process (for citations).

5. **Steps order:** Steps are appended in the order they happen: ai_step after each call_model, tool_step after each call_tool. This matches the test expectation ["ai", "tool", "ai"].

6. **Empty reply handling:** If the agent stops at the limit without a final answer, `reply` is an empty string `""`, and handler.py replaces it with the Finance team fallback message.
