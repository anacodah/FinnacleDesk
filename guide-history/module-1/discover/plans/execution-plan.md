# Execution Plan - Module 1

## Files to Change

### 1. `gemini_client.py` - Add the call_gemini() implementation
**Current state:** The function body raises `NotImplementedError`.

**Changes:**
- Create an internal helper function `_make_api_call()` that wraps the actual `genai.Client().models.generate_content()` call
- Apply tenacity's `@retry` decorator to the helper with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`
- In the main `call_gemini()` function:
  - Record start time with `time.time()`
  - Create the Gemini client with the API key from environment
  - Call the helper function with retry logic
  - Extract the reply text (or empty string if none)
  - Read token counts from `response.usage_metadata`
  - Calculate duration
  - Return the dict with `reply`, `usage_metadata`, and `duration`
- If all retries fail, catch the exception and raise `GeminiAPIError` with a short message

**Why:** This is the only file that needs changes. The helper function pattern lets tenacity handle retries while we measure total duration in the outer function.

## Tests to Write

No new test files needed. The existing `tests/test_module1.py` already has comprehensive tests:
- `test_it_returns_the_answer`: verifies the reply comes through
- `test_it_returns_the_real_token_counts`: checks token counts are read from response
- `test_it_sends_the_question_and_the_instruction`: confirms correct API parameters
- `test_it_reports_how_long_the_call_took`: validates duration tracking
- `test_a_failure_is_retried`: confirms retry on failure
- `test_it_gives_up_after_three_attempts`: verifies 3-attempt limit
- `test_live_gemini_answers`: (skipped unless RUN_LIVE=1) tests against real API

**Run:** `uv run pytest tests/test_module1.py` to verify all tests pass.

## Tests to Run

After implementing the code, run these validations in order:

1. **Unit tests:** `uv run pytest tests/test_module1.py`
   - Expected: All tests pass except the live test which is skipped
   - This uses fake Gemini so no API key is consumed

2. **CLI test:** `uv run ask.py "What is FinnacleDesk?" --as E012`
   - Expected: JSON output with a reply and usage showing real token counts > 0
   - This calls the real Gemini API

3. **Full check:** `uv run check.py`
   - Expected: All 7 checks pass (env settings, chat page, endpoints, Gemini API, LangSmith, handler)

4. **Chat page route test:** Use FastAPI TestClient to POST to `/api/chat`
   - Expected: Response with reply, steps, and usage fields
   - Covered by `check.py`'s `check_chat_endpoint()` function

## What We Will NOT Do

- **No changes to other files:** `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/` directory, and `tests/test_module1.py` remain unchanged
- **No new dependencies:** All required libraries (google-genai, langsmith, tenacity, dotenv) are already in `pyproject.toml`
- **No logging inside call_gemini():** Per requirements Q6, the function stays silent
- **No modification of the @traceable decorator:** The existing line stays exactly as-is
- **No new test files:** The existing test coverage is sufficient
- **No changes to library versions:** Keep `pytest==9.2.0` and other versions as specified

## Work Breakdown

This is one unit of work:
1. Implement the `call_gemini()` function body with retry logic, timing, and token extraction
2. Run all three validation checks (pytest, ask.py, check.py)
3. Verify via chat page route if needed

Estimated complexity: Small (one function, well-defined behavior, existing tests)
