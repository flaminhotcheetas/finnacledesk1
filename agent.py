"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time

from google.genai import types
from langgraph.graph import END, StateGraph
from mcp import ClientSession
from typing_extensions import TypedDict

import model_tools

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class State(TypedDict):
    """State for the agent graph."""
    conversation: list  # list of types.Content objects
    reply: str  # the model's final text answer
    steps: list  # list of step dicts (from ai_step and tool_step)
    ai_calls: int  # count of AI calls made
    input_tokens: int  # cumulative input tokens
    output_tokens: int  # cumulative output tokens
    total_tokens: int  # cumulative total tokens
    tool_results: list  # list of {"name": ..., "data": ...} dicts
    pending_tool_calls: list  # tool calls from the last AI response


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    
    # Define the step functions as nested functions so they can access session and asker_id
    async def model_step(state: State) -> State:
        """Call the AI model and update state."""
        tools = await model_tools.list_tools(session)
        result = await model_tools.call_model(state["conversation"], tools)
        
        # Update counters
        new_ai_calls = state["ai_calls"] + 1
        new_input_tokens = state["input_tokens"] + result["usage_metadata"]["input_tokens"]
        new_output_tokens = state["output_tokens"] + result["usage_metadata"]["output_tokens"]
        new_total_tokens = state["total_tokens"] + result["usage_metadata"]["total_tokens"]
        
        # Add AI step to steps list
        new_steps = state["steps"] + [model_tools.ai_step(new_ai_calls, result)]
        
        # Update reply if the model gave text
        new_reply = result["text"] if result["text"] else state["reply"]
        
        # Store tool calls for routing and tool step
        new_pending_tool_calls = result["tool_calls"]
        
        # Append model's Content to conversation
        new_conversation = state["conversation"] + [result["content"]]
        
        return {
            **state,
            "conversation": new_conversation,
            "reply": new_reply,
            "steps": new_steps,
            "ai_calls": new_ai_calls,
            "input_tokens": new_input_tokens,
            "output_tokens": new_output_tokens,
            "total_tokens": new_total_tokens,
            "pending_tool_calls": new_pending_tool_calls,
        }
    
    async def tool_step(state: State) -> State:
        """Call the requested tools and update state."""
        calls_and_results = []
        new_steps = state["steps"].copy()
        new_tool_results = state["tool_results"].copy()
        
        for tool_call in state["pending_tool_calls"]:
            start = time.time()
            try:
                result = await model_tools.call_tool(session, tool_call.name, dict(tool_call.args), asker_id)
            except Exception as e:
                result = e
            elapsed = time.time() - start
            
            # Add tool step to steps list
            new_steps.append(model_tools.tool_step(tool_call.name, result, elapsed))
            
            # Add to tool_results for handler.py
            new_tool_results.append({"name": tool_call.name, "data": result})
            
            # Collect for tool_reply
            calls_and_results.append((tool_call, result))
        
        # Create tool reply message and append to conversation
        tool_reply_content = model_tools.tool_reply(calls_and_results)
        new_conversation = state["conversation"] + [tool_reply_content]
        
        return {
            **state,
            "conversation": new_conversation,
            "steps": new_steps,
            "tool_results": new_tool_results,
            "pending_tool_calls": [],  # Clear pending tool calls
        }
    
    def route_after_model(state: State) -> str:
        """Decide where to go after the model step."""
        # Stop if we've reached the limit
        if state["ai_calls"] >= MAX_AI_CALLS:
            return END
        
        # Go to tools if the model requested them
        if state["pending_tool_calls"]:
            return "tools"
        
        # Otherwise we're done
        return END
    
    # Build the graph
    graph = StateGraph(State)
    graph.add_node("model", model_step)
    graph.add_node("tools", tool_step)
    graph.set_entry_point("model")
    graph.add_conditional_edges("model", route_after_model, {"tools": "tools", END: END})
    graph.add_edge("tools", "model")
    app = graph.compile()
    
    # Create initial state
    initial_state: State = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "reply": "",
        "steps": [],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": [],
        "pending_tool_calls": [],
    }
    
    # Run the graph
    final_state = await app.ainvoke(initial_state)
    
    # Return the result dict
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
