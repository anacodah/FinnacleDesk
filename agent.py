"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import StateGraph, START, END
from mcp import ClientSession

import model_tools

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """The state that flows through the LangGraph."""
    conversation: list  # list of types.Content objects
    tools: list  # the MCP tools (fetched once)
    ai_calls: int
    input_tokens: int
    output_tokens: int
    total_tokens: int
    steps: list  # the "What I did" entries
    tool_results: list  # [{"name": tool_name, "data": result}, ...]
    reply: str  # the final answer text
    session: ClientSession
    asker_id: str


async def model_step(state: AgentState) -> AgentState:
    """Call the AI model and update the state."""
    # Fetch tools once if not already done
    if not state["tools"]:
        state["tools"] = await model_tools.list_tools(state["session"])
    
    # Call the model
    result = await model_tools.call_model(state["conversation"], state["tools"])
    
    # Update state
    state["conversation"].append(result["content"])
    state["ai_calls"] += 1
    state["input_tokens"] += result["usage_metadata"]["input_tokens"]
    state["output_tokens"] += result["usage_metadata"]["output_tokens"]
    state["total_tokens"] += result["usage_metadata"]["total_tokens"]
    state["steps"].append(model_tools.ai_step(state["ai_calls"], result))
    state["reply"] = result["text"]
    
    return state


async def tool_step(state: AgentState) -> AgentState:
    """Call all requested tools and update the state."""
    # Get the last message (the model's reply with tool calls)
    last_message = state["conversation"][-1]
    tool_calls = [p.function_call for p in last_message.parts if p.function_call]
    
    calls_and_results = []
    for call in tool_calls:
        start = time.time()
        try:
            result = await model_tools.call_tool(
                state["session"], 
                call.name, 
                dict(call.args), 
                state["asker_id"]
            )
        except Exception as e:
            result = e
        
        calls_and_results.append((call, result))
        seconds = time.time() - start
        state["steps"].append(model_tools.tool_step(call.name, result, seconds))
        
        # Store successful tool results for citation extraction
        if not isinstance(result, Exception):
            state["tool_results"].append({"name": call.name, "data": result})
    
    # Add tool results back into the conversation
    state["conversation"].append(model_tools.tool_reply(calls_and_results))
    
    return state


def route_after_model(state: AgentState) -> str:
    """Decide where to go after the model step."""
    # Get the last message
    last_message = state["conversation"][-1]
    
    # Check if the model requested tools
    has_tool_calls = any(p.function_call for p in last_message.parts if hasattr(p, 'function_call'))
    
    # Route to tools if requested and under the limit
    if has_tool_calls and state["ai_calls"] < MAX_AI_CALLS:
        return "tool_step"
    
    return END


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
    # Build the graph
    graph = StateGraph(AgentState)
    
    # Add nodes
    graph.add_node("model_step", model_step)
    graph.add_node("tool_step", tool_step)
    
    # Set entry point
    graph.add_edge(START, "model_step")
    
    # Add conditional edge from model_step
    graph.add_conditional_edges(
        "model_step",
        route_after_model,
        {"tool_step": "tool_step", END: END}
    )
    
    # Add edge from tool_step back to model_step
    graph.add_edge("tool_step", "model_step")
    
    # Compile the graph
    app = graph.compile()
    
    # Create initial state
    initial_state: AgentState = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "tools": [],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "steps": [],
        "tool_results": [],
        "reply": "",
        "session": session,
        "asker_id": asker_id,
    }
    
    # Run the graph
    final_state = await app.ainvoke(initial_state)
    
    # Return the result
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
