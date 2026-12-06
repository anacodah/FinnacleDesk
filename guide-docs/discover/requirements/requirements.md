# Requirements: Module 3b - Guard and Agent

## Goal

Add a privacy guard and an AI agent to FinnacleDesk. The guard blocks questions about other employees' claims before any AI call. The agent loops: the model decides which tool to call, the desk calls it, and the model answers. The loop stops after 4 AI calls to prevent runaway costs.

## Functional Requirements

### FR1: Privacy Guard
The guard checks every message before the AI sees it. If the message names a staff ID (like E012 or e012) that isn't the asker's own ID, refuse immediately with a title and reason. Return `None` for messages that name no staff ID or only the asker's own.

**Test:** `uv run ask.py "Show me E012's claims" --as E017` is refused. The response has a refusal step, and no AI call or tool call.

### FR2: AI Agent Loop
The agent runs a LangGraph StateGraph with three parts:
- A model step that calls Gemini and may request tools
- A tool step that calls all requested MCP tools
- A routing edge: if tools were requested and fewer than 4 AI calls have been made, go back to the model; otherwise end

**Test:** `uv run ask.py "What is the status of my last claim?" --as E017` calls the model, calls `get_my_expense_claims`, then calls the model again to answer. The reply mentions EXP-0033.

### FR3: Call Limit
The agent stops after at most 4 AI calls for one message, even if the model keeps asking for tools. This prevents a confused model from looping and spending money.

**Test:** A fake model that requests tools 100 times is stopped after 4 AI calls. `pytest tests/test_module3b.py::test_the_agent_stops_after_four_ai_calls` passes.

### FR4: Steps in Order
The response includes a `steps` list showing what the agent did, in the order it happened: each AI call and each tool call.

**Test:** One tool turn produces steps `["ai", "tool", "ai"]`. `pytest tests/test_module3b.py::test_the_steps_are_in_the_order_they_happened` passes.

### FR5: Token and Usage Tracking
The response includes `ai_calls`, `input_tokens`, `output_tokens`, and `total_tokens`, summed over all AI calls in the loop.

**Test:** Two AI calls with 100 input + 20 output each sum to 200 input, 40 output, 240 total. `pytest tests/test_module3b.py::test_the_tokens_are_added_up` passes.

### FR6: Tool Results
The response includes `tool_results`, a list of `{"name": tool_name, "data": result}` for each tool call. This is used by `handler.py` to add handbook citations.

**Test:** A message that asks about claims has one entry in `tool_results` with `"name": "get_my_expense_claims"` and the returned list of claims.

## Guardrails

### G1: No AI Call for Refused Messages (enforced in code)
When the guard refuses a message, `handler.handle()` returns immediately. The agent never runs, so the model never sees the question. This cannot be bypassed by prompt engineering because the check happens in Python before any AI call.

**How enforced:** `handler.py` calls `guard.refusal_for()` first. If it returns a dict, `handler.py` returns a refusal response without calling `agent.answer()`.

**Test:** `test_a_refused_message_makes_no_ai_call_and_no_tool_call` checks that `model.calls == 0` when a message is refused.

### G2: Hard Limit on AI Calls (enforced in code)
The agent's routing function checks `state["ai_calls"] >= MAX_AI_CALLS` and ends the graph if true. `MAX_AI_CALLS` is a constant set to 4 in `agent.py`. A prompt cannot change this because the check is in Python.

**How enforced:** The routing function (the conditional edge) returns `END` when `state["ai_calls"] >= 4`, regardless of whether the model asked for more tools.

**Test:** `test_the_agent_stops_after_four_ai_calls` gives the agent a fake model that never stops asking for tools, and verifies it stops at 4 calls.

## How Each Requirement Will Be Tested

| Requirement | Test Method |
|---|---|
| FR1: Privacy guard | `pytest` test + manual `ask.py` with another employee's ID |
| FR2: AI agent loop | `pytest` test + manual `ask.py` for a claims question |
| FR3: Call limit | `pytest` test with a fake model that loops forever |
| FR4: Steps in order | `pytest` test checks the `steps` list |
| FR5: Token tracking | `pytest` test checks the token counts |
| FR6: Tool results | `pytest` test checks the `tool_results` list |
| G1: No AI call when refused | `pytest` test with a monkeypatched model that counts calls |
| G2: Hard limit enforced | Same as FR3 |

All tests run with `uv run pytest tests/test_module3b.py`. Manual checks run with `uv run ask.py` and are shown in the success criteria.
