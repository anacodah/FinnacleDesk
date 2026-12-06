# Requirements Verification Questions: Module 3b

## Question 1: Staff ID matching precision
When checking if a message names another employee's ID, should the guard:
- **A. Match only whole staff IDs (E012, e012) but not partial matches like "E01" or "E0123"** (recommended)
- B. Match any occurrence including partial matches
- C. Match only at word boundaries
- D. Other (please describe)

**Why A:** Staff IDs have a specific format (letter + 3 digits). Partial matches might catch false positives in numbers or codes that aren't staff IDs.

[Answer]: A

---

## Question 2: Mixed case in staff IDs
The context says people may type "e012". Should the guard:
- **A. Accept both uppercase and lowercase (E012, e012, E017, e017) as staff IDs** (recommended)
- B. Only match uppercase (E012, E017)
- C. Only match the exact case the asker types
- D. Other (please describe)

**Why A:** The test file shows both "E012" and "e012" as examples, and real users type inconsistently.

[Answer]:A

---

## Question 3: State structure for the agent
The LangGraph state should track:
- **A. The conversation (list of Content objects), AI call count, tokens, steps, tool results, and final reply** (recommended)
- B. Only the conversation and reply
- C. The conversation, tokens and reply
- D. Other (please describe)

**Why A:** The return dict needs `reply`, `steps`, `ai_calls`, token counts and `tool_results`. All must be accumulated through the graph.

[Answer]: A. The return dict needs `reply`, `steps`, `ai_calls`, token counts and `tool_results`. All must be accumulated through the graph.

---

## Question 4: When to end the graph
The agent should end when:
- **A. The model returns text without tool calls, OR 4 AI calls have been made (whichever comes first)** (recommended)
- B. Only when the model returns text
- C. Only when 4 AI calls are reached
- D. Other (please describe)

**Why A:** The model answers when it has enough information, but a confused model must not loop past 4 calls.

[Answer]: A

---

## Question 5: Tool call error handling
If a tool call fails (raises an exception):
- **A. Pass the error to the model as a function response so it can explain or retry** (recommended)
- B. Stop the agent and return an error message
- C. Skip the failed tool and continue
- D. Other (please describe)

**Why A:** `tool_reply()` accepts `(tool_call, result_or_error)`, and Gemini can handle tool errors in its next turn.

[Answer]: A

---

## Question 6: Steps order
The steps list should show:
- **A. Each AI call and each tool call in the exact order they happened** (recommended)
- B. All AI calls first, then all tool calls
- C. Only tool calls
- D. Other (please describe)

**Why A:** The test checks `kinds == ["ai", "tool", "ai"]` for one tool turn. This shows the user what the agent did, in sequence.

[Answer]: A

---

## Assumptions

1. **Staff ID format:** Staff IDs are one letter followed by exactly three digits (E012, e017, etc.). The guard uses a regex like `r'\b[eE]\d{3}\b'` to find them.

2. **Refusal format:** `guard.refusal_for()` returns `{"title": "...", "reason": "..."}` when refusing, or `None` when the message is allowed. The title and reason are plain English for the employee to read.

3. **LangGraph structure:** The graph has three parts:
   - A `model_step` node that calls the AI model and updates state
   - A `tool_step` node that calls all requested tools and updates state
   - A routing function that decides: go to `tool_step` if tools were requested and under the limit, otherwise END

4. **State changes:** All state updates (appending to conversation, incrementing counts, adding steps) happen inside the node functions, not in the routing edge.

5. **Conversation format:** The conversation is a list of `google.genai.types.Content` objects. It starts with the user's message and grows as the model replies and tools return results.

6. **Given helpers are complete:** I will use `call_model()`, `call_tool()`, `tool_reply()`, `ai_step()` and `tool_step()` exactly as provided, without modifying or wrapping them.
