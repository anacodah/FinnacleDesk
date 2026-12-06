# Execution Plan: Module 3b

## Files to Change

### 1. `guard.py`
**What:** Fill in `refusal_for(text, asker_id)`

**How:** Use a regex to find all staff IDs in the message (pattern: letter + 3 digits, case-insensitive, word boundaries). Compare each found ID to the asker's ID (case-insensitive). If any found ID doesn't match the asker's, return `{"title": "Access denied", "reason": "You can only view your own expense claims."}`. Otherwise return `None`.

**Why this order:** The guard runs first in `handler.py`, so it makes sense to fill it first. It's also simpler than the agent (one function vs a graph).

---

### 2. `agent.py`
**What:** Fill in `answer(session, text, asker_id)`

**How:** Build a LangGraph `StateGraph` with:
- **State schema:** TypedDict with `conversation` (list of Content), `tools` (list of tool dicts), `ai_calls` (int), `input_tokens` (int), `output_tokens` (int), `total_tokens` (int), `steps` (list), `tool_results` (list), `reply` (str), `session` (ClientSession), and `asker_id` (str).
- **model_step node:** Call `list_tools()` if tools not yet listed, then `call_model(state["conversation"], state["tools"])`. Append the returned `content` to conversation, increment `ai_calls`, add tokens, add an `ai_step()`, and store the reply text.
- **tool_step node:** For each tool call in the last model reply, call `call_tool()` and collect results. Append `tool_reply()` to conversation, add `tool_step()` entries, and store tool results.
- **Routing edge:** After model_step, check if the model asked for tools AND `ai_calls < MAX_AI_CALLS`. If yes, go to tool_step. Otherwise END. After tool_step, always go back to model_step.
- **Entry point:** model_step
- **Compile and invoke:** Return the final state's `reply`, `steps`, `ai_calls`, tokens, and `tool_results`.

**Why this order:** The agent depends on the guard being done conceptually (the guard runs first), but technically it's independent. I'm doing it second because it's more complex.

---

## Tests to Write

No new test files. The locked test file `tests/test_module3b.py` covers all the requirements. I'll run:
- `uv run pytest tests/test_module3b.py` for the full suite
- `uv run ask.py` with the success criteria examples
- `uv run check.py` for the validation checks

---

## What I Will Not Do

1. **Conversation memory across messages:** The full build adds this, but it's not in this module. Each message starts a fresh graph.

2. **Questions back to the user:** The full build can ask clarifying questions. This module's agent goes straight from question to answer.

3. **YAML allow-list for tools:** The full build restricts which employee can use which tool. This module's MCP server already enforces the asker check in `_meta`, so a YAML layer isn't needed here.

4. **Additional test files:** The locked tests are comprehensive. I won't add my own unless a gap appears during implementation.

5. **Changes to given files:** `mcp_runtime.py`, `model_tools.py`, `handler.py`, and `tests/test_module3b.py` are locked.

---

## Order of Work

1. Fill `guard.refusal_for()` in `guard.py`
2. Fill `agent.answer()` in `agent.py`
3. Run `uv run pytest tests/test_module3b.py`
4. Run the 4 manual checks with `ask.py`
5. Run `uv run check.py`
6. Fix any failures and re-run tests
