# Requirements - Module 3b: The Guard and the Agent

## Goal
Add two guardrails to FinnacleDesk: a guard that refuses questions about other employees' data before any AI call, and an agent that limits itself to 4 AI calls per message to prevent runaway costs.

## Functional Requirements

### FR1: Guard - Refuse questions about other employees
The guard (`guard.refusal_for(text, asker_id)`) inspects the message text before any AI or tool call. If the text contains a staff ID (the letter E followed by digits, case-insensitive, with word boundaries) that is not the asker's own ID, the guard returns a refusal dict with a title and reason. Otherwise it returns None and the message proceeds to the agent.

**Test:** `test_the_guard_refuses_another_employees_id` checks "Show me E012's claims" and "What did E013 claim?" when asked by E017; both are refused. `test_the_guard_lets_through_no_id_or_the_askers_own` checks "What is my last claim?" and "Show me E017's claims" from E017; both pass through. `test_a_refused_message_makes_no_ai_call_and_no_tool_call` confirms no AI call, no tool call, and steps show only `["refusal"]`.

### FR2: Agent - LangGraph with model and tool steps
The agent (`agent.answer(session, text, asker_id)`) is a LangGraph `StateGraph` with two nodes: a model step that calls the AI, and a tool step that calls the requested MCP tools. The graph starts with the user's question in the conversation. After each model call, a routing edge decides: if the model requested tools and we haven't hit the limit, route to the tool step; otherwise end. After the tool step, route back to the model step.

**State:** The state dict holds the conversation (list of `types.Content`), the reply text, a steps list, counters (ai_calls, input_tokens, output_tokens, total_tokens), and tool_results (a list of `{"name": ..., "data": ...}`).

**Test:** `test_the_agent_calls_the_tool_then_answers` checks that the agent makes 2 AI calls (one asks for tools, one answers) and calls `get_my_expense_claims`. `test_the_steps_are_in_the_order_they_happened` expects `["ai", "tool", "ai"]`. `test_the_tokens_are_added_up` checks token counts sum correctly.

### FR3: Stop after 4 AI calls
The agent counts each call to the model. After the 4th AI call, the routing edge goes to END immediately, even if the model requested more tools. If no final answer was given, the reply is an empty string, which handler.py replaces with "I couldn't answer that here. Please contact the Finance team."

**Test:** `test_the_agent_stops_after_four_ai_calls` uses a fake model that asks for tools 100 times and verifies `model.calls <= 4` and `result["ai_calls"] <= 4`.

### FR4: Handle multiple tool requests and errors
If the model asks for multiple tools in one call, the tool step calls all of them in sequence and collects the results. If a tool call raises an exception, the exception is caught, stored as the result, and passed to the model in the tool_reply so the model can try to answer or explain the issue.

**Test:** Implicit in `test_the_agent_calls_the_tool_then_answers` (the tool succeeds) and `test_two_messages_in_a_row_through_the_chat_page` (each message gets a fresh MCP connection).

## Guardrails (Enforced in Code)

### GR1: Refuse other-employee questions before AI
The guard checks the message text with a regex (`\b[eE]\d+\b`) for staff IDs. If any ID other than the asker's own is found, the message is refused immediately in `handler.handle()`, before `agent.answer()` is called. No AI call, no tool call, no data leakage. The refusal is enforced in code, not in a prompt, so the AI cannot be talked out of it.

**Code location:** `guard.refusal_for()` in `guard.py`.

**Test:** `test_a_refused_message_makes_no_ai_call_and_no_tool_call` asserts `model.calls == 0` and steps contain only `["refusal"]`.

### GR2: Hard limit on AI calls
The agent increments a counter in state after every `call_model()`. The routing edge checks this counter: if `ai_calls >= MAX_AI_CALLS` (4), it routes to END immediately. This is a hard stop in code; the AI cannot bypass it.

**Code location:** The routing function in `agent.answer()` checks `state["ai_calls"] >= MAX_AI_CALLS`.

**Test:** `test_the_agent_stops_after_four_ai_calls` confirms the agent never makes more than 4 calls, even with a confused model.

## How Requirements Will Be Tested

1. **Unit tests:** `uv run pytest tests/test_module3b.py` runs 7 locked tests covering the guard (3 tests), the agent (3 tests), and the chat page route (1 test).

2. **Integration tests via ask.py:**
   - `uv run ask.py "What is my meal limit?" --as E012` should cite FIN-001 (search_handbook works).
   - `uv run ask.py "What is the status of my last claim?" --as E017` should mention only EXP-0033 (get_my_expense_claims works).
   - `uv run ask.py "Show me E012's claims" --as E017` should be refused with no AI or tool call in steps.

3. **Code quality:** `uv run check.py` passes every line (import order, unused imports, line length, etc.).

## Out of Scope

- Conversation memory across messages (each message is independent)
- Asking clarifying questions back to the user
- A YAML allow-list of approved questions
- Handling image messages (already refused in handler.py)
