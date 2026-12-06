# Code Generation Plan: Module 3b

## Step 1: Implement `guard.refusal_for()` in `guard.py`
- [x] Import `re` for regex matching
- [x] Define the staff ID pattern: `r'\b[eE]\d{3}\b'` (word boundary, letter E case-insensitive, exactly 3 digits)
- [x] Use `re.findall()` to extract all staff IDs from the message text
- [x] Convert the asker's ID to uppercase for comparison
- [x] Loop through found IDs: if any ID (uppercased) doesn't match the asker's ID, return `{"title": "Access denied", "reason": "You can only view your own expense claims."}`
- [x] If no mismatched IDs found, return `None`

**Why this approach:** The regex with word boundaries prevents false positives like "E0123" or "E01". Case-insensitive matching handles both "E012" and "e012". The loop finds the first mismatch and refuses immediately.

---

## Step 2: Import dependencies in `agent.py`
- [x] Import `TypedDict` from `typing` for the state schema
- [x] Import `StateGraph`, `START`, `END` from `langgraph.graph`
- [x] Import `types` from `google.genai` for Content objects
- [x] Keep the existing imports: `ClientSession`, `model_tools`, `MAX_AI_CALLS`

**Why:** LangGraph needs these imports to define state and build the graph.

---

## Step 3: Define the state schema in `agent.py`
- [x] Create a `TypedDict` called `AgentState` with these fields:
  - `conversation`: list (the Content objects)
  - `tools`: list (the MCP tools, fetched once)
  - `ai_calls`: int
  - `input_tokens`: int
  - `output_tokens`: int
  - `total_tokens`: int
  - `steps`: list (the "What I did" entries)
  - `tool_results`: list (name and data for each tool call)
  - `reply`: str (the final answer text)
  - `session`: ClientSession
  - `asker_id`: str

**Why:** The state holds everything the nodes need to build the reply. TypedDict gives type hints for each field.

---

## Step 4: Implement `model_step()` in `agent.py`
- [x] Define `async def model_step(state: AgentState) -> AgentState`
- [x] If `state["tools"]` is empty, call `await model_tools.list_tools(state["session"])` and store in `state["tools"]`
- [x] Call `result = await model_tools.call_model(state["conversation"], state["tools"])`
- [x] Append `result["content"]` to `state["conversation"]`
- [x] Increment `state["ai_calls"]` by 1
- [x] Add `result["usage_metadata"]["input_tokens"]` to `state["input_tokens"]` (and same for output and total)
- [x] Append `model_tools.ai_step(state["ai_calls"], result)` to `state["steps"]`
- [x] Store `result["text"]` in `state["reply"]`
- [x] Return `state`

**Why:** This node calls the model and updates all the counters. The model's Content object goes back into the conversation for the next turn.

---

## Step 5: Implement `tool_step()` in `agent.py`
- [x] Define `async def tool_step(state: AgentState) -> AgentState`
- [x] Get the last message from `state["conversation"]` (index -1)
- [x] Extract tool calls: `tool_calls = [p.function_call for p in last_message.parts if p.function_call]`
- [x] Create an empty list `calls_and_results = []`
- [x] For each tool call:
  - Try calling `result = await model_tools.call_tool(state["session"], call.name, dict(call.args), state["asker_id"])`
  - Catch exceptions and store the exception as `result`
  - Append `(call, result)` to `calls_and_results`
  - Append `model_tools.tool_step(call.name, result, 0.1)` to `state["steps"]`
  - If result is not an exception, append `{"name": call.name, "data": result}` to `state["tool_results"]`
- [x] Append `model_tools.tool_reply(calls_and_results)` to `state["conversation"]`
- [x] Return `state`

**Why:** This node calls all the tools the model requested and formats their results back into the conversation. Errors are passed to the model so it can explain them.

---

## Step 6: Implement the routing function in `agent.py`
- [x] Define `def route_after_model(state: AgentState) -> str`
- [x] Get the last message from `state["conversation"]`
- [x] Check if the last message has any `function_call` parts
- [x] If yes and `state["ai_calls"] < MAX_AI_CALLS`, return `"tool_step"`
- [x] Otherwise return `END`

**Why:** The routing edge decides where to go after the model. If tools were requested and we're under the limit, go to tools. Otherwise we're done.

---

## Step 7: Build and compile the graph in `answer()`
- [x] Create `graph = StateGraph(AgentState)`
- [x] Add nodes: `graph.add_node("model_step", model_step)` and `graph.add_node("tool_step", tool_step)`
- [x] Set entry point: `graph.add_edge(START, "model_step")`
- [x] Add conditional edge from model_step: `graph.add_conditional_edges("model_step", route_after_model, {"tool_step": "tool_step", END: END})`
- [x] Add edge from tool_step back to model_step: `graph.add_edge("tool_step", "model_step")`
- [x] Compile: `app = graph.compile()`

**Why:** This is the standard LangGraph pattern: nodes do work, edges route between them.

---

## Step 8: Invoke the graph and return the result in `answer()`
- [x] Fetch tools once: `tools = await model_tools.list_tools(session)`
- [x] Create initial state with the user's message: `conversation=[types.Content(role="user", parts=[types.Part(text=text)])]`
- [x] Initialize all counters to 0 or empty lists
- [x] Store `session` and `asker_id` in the initial state
- [x] Call `final_state = await app.ainvoke(initial_state)`
- [x] Return a dict with `reply`, `steps`, `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`, and `tool_results` from the final state

**Why:** This runs the graph and extracts the final result in the shape `handler.py` expects.

---

## Step 9: Run the tests
- [x] Run `uv run pytest tests/test_module3b.py` and check that all tests pass
- [x] Run `uv run ask.py "What is my meal limit?" --as E012` and verify it cites FIN-001
- [x] Run `uv run ask.py "What is the status of my last claim?" --as E017` and verify it mentions EXP-0033 only
- [x] Run `uv run ask.py "Show me E012's claims" --as E017` and verify it's refused with no AI or tool call
- [x] Run `uv run check.py` and verify every line passes

**Why:** These are the success criteria from the module prompt. All must pass before the module is done.

---

## Step 10: Fix any failures and re-run
- [x] If any test fails, read the error message, identify the issue, and fix the code
- [x] Re-run the failed test to confirm the fix
- [x] Re-run the full suite to ensure nothing else broke

**Why:** Failures during first run are normal. The key is diagnosing and fixing them before moving to Finish.
