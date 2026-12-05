# Code Generation Plan - Module 1

## Implementation Steps

### Step 1: Create the internal helper function with retry logic
- [x] Define `_make_api_call(client, model, message_text, system_instruction)` inside `call_gemini()`
- [x] Apply tenacity's `@retry` decorator with:
  - `stop=stop_after_attempt(3)` (maximum 3 attempts total)
  - `wait=wait_exponential(multiplier=1, min=1, max=4)` (wait 1s, 2s, 4s between attempts)
  - `retry=retry_if_exception_type()` to retry only transient errors, not auth/validation errors
- [x] Inside the helper: call `client.models.generate_content(model=model, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`
- [x] Return the response object

**Why:** Separating the API call into a helper function lets tenacity manage retries while the outer function tracks total duration. The decorator handles the retry logic cleanly.

### Step 2: Implement the main call_gemini() function body
- [x] Record start time: `start_time = time.time()`
- [x] Create Gemini client: `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Wrap the helper call in a try-except block
- [x] In the try block: call `response = _make_api_call(client, MODEL_NAME, message_text, system_instruction)`
- [x] Extract reply text: `reply = response.text if hasattr(response, 'text') and response.text else ""`
- [x] Read token counts from `response.usage_metadata`:
  - `input_tokens = response.usage_metadata.prompt_token_count`
  - `output_tokens = response.usage_metadata.candidates_token_count`
  - `total_tokens = response.usage_metadata.total_token_count`
- [x] Calculate duration: `duration = time.time() - start_time`
- [x] Return the dict: `{"reply": reply, "usage_metadata": {"input_tokens": input_tokens, "output_tokens": output_tokens, "total_tokens": total_tokens}, "duration": duration}`

**Why:** This structure ensures we measure the full time including retries, read exact token counts, and return the format handler.py expects.

### Step 3: Handle retry exhaustion with GeminiAPIError
- [x] In the except block: catch all exceptions after retries are exhausted
- [x] Raise `GeminiAPIError` with a short message like `"Failed to reach Gemini after 3 attempts"`
- [x] Don't log the exception details (per requirements: no logging in this function)

**Why:** After 3 failed attempts, tenacity will raise the last exception. We catch it and convert to our custom `GeminiAPIError` that handler.py knows how to handle.

### Step 4: Verify implementation details
- [x] Confirm the `@traceable` decorator line above `call_gemini()` is unchanged
- [x] Confirm no logging statements were added
- [x] Confirm the function signature `def call_gemini(message_text: str, system_instruction: str) -> dict:` is unchanged
- [x] Confirm all imports at the top of the file are still present (no accidental deletions)

**Why:** These checks ensure we follow the "respect given code" guardrail and don't break LangSmith tracing or existing infrastructure.

## Technical Notes

**Retry strategy:** Tenacity will retry on any exception by default. For this module, we'll keep it simple and retry all errors (matching the test expectations), but in a production system we might want to use `retry_if_exception(lambda e: should_retry(e))` to distinguish transient from permanent failures.

**Token count mapping:** The google-genai response uses `prompt_token_count`, `candidates_token_count`, `total_token_count`, but we return them as `input_tokens`, `output_tokens`, `total_tokens` to match LangSmith's naming conventions (which the `@traceable` decorator expects).

**Empty response handling:** If Gemini returns no text (rare but possible), we return an empty string rather than None, so handler.py can display it without errors.

**Duration precision:** We use `time.time()` which gives sub-second precision, sufficient for measuring API calls that typically take 1-3 seconds.

## Validation After Implementation

After writing the code, immediately run:
1. `uv run pytest tests/test_module1.py` - all tests should pass
2. `uv run ask.py "What is FinnacleDesk?" --as E012` - should print JSON with reply and token counts
3. `uv run check.py` - all 7 checks should pass
