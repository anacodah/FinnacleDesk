# Requirements Verification Questions - Module 1

## Question 1: Error handling scope
When a Gemini API call fails (e.g., 503 overload, network timeout, invalid request), which errors should trigger a retry vs. immediate failure?

**Options:**
A. Retry all errors (network, rate limit, overload, auth) up to 3 attempts
B. Retry only transient errors (503, 429, network timeout); fail immediately on auth/validation errors (401, 400)
C. Retry only 503 overload errors; fail immediately on everything else
D. Other (please describe)

**Recommended:** B

[Answer]:B. Retry only transient errors (503, 429, network timeout); fail immediately on auth/validation errors (401, 400)

---

## Question 2: Return value when response has no text
If Gemini returns a response with `usage_metadata` but no text (empty or missing `.text` attribute), what should `call_gemini()` return?

**Options:**
A. Return `{"reply": "", "usage_metadata": {...}, "duration": ...}` with an empty string
B. Raise `GeminiAPIError` because a response without text is a failure
C. Return a default message like "No response generated"
D. Other (please describe)

**Recommended:** A - Return empty string. The handler can decide how to present it, and we still have token counts for LangSmith.

[Answer]: A

---

## Question 3: Timing measurement
Should `duration` include only the successful call, or the total time including all retry attempts?

**Options:**
A. Total time including all retries and waits
B. Only the final successful call
C. Only the Gemini API call time, excluding retry waits
D. Other (please describe)

**Recommended:** A - Total time. This shows the real user-facing latency and helps identify when retries are adding significant delay.

[Answer]: A

---

## Question 4: GeminiAPIError message content
When all 3 attempts fail, what information should the `GeminiAPIError` message contain?

**Options:**
A. Generic message: "Gemini API unavailable after 3 attempts"
B. Include the last error type/message: "Gemini API failed: 503 Service overloaded"
C. Include attempt count and last error: "Failed after 3 attempts: 503 Service overloaded"
D. Other (please describe)

**Recommended:** C - Gives enough context for debugging without exposing internal details to end users (handler.py converts it to a friendly message).

[Answer]: A short message such as 'Failed to reach Gemini after 3 attempts'; handler.py turns it into the friendly reply. Nothing logs the key or the settings.

---

## Question 5: Exponential backoff parameters
The task specifies `wait_exponential(multiplier=1, min=1, max=4)`. Should we use these exact values or adjust them?

**Options:**
A. Use exactly as specified: multiplier=1, min=1, max=4
B. Adjust for faster retries: multiplier=0.5, min=0.5, max=2
C. Adjust for more spacing: multiplier=2, min=2, max=8
D. Other (please describe)

**Recommended:** A - Follow the specification exactly as given in the task rules.

[Answer]: A

---

## Question 6: Logging during retries
Should the function log retry attempts, or stay silent and let the decorator/tests observe behavior?

**Options:**
A. Log each retry attempt at INFO level with attempt number and error
B. Log only when all retries are exhausted, at ERROR level
C. No logging at all inside call_gemini() - let tests and tracing handle it
D. Other (please describe)

**Recommended:** A - Helpful for debugging and monitoring in production, shows retry behavior without cluttering output.

[Answer]: C

---

## Assumptions

1. **Tenacity decorator placement:** The `@retry` decorator from tenacity will wrap the actual API call logic inside `call_gemini()`, not the outer function itself, so we can still measure total duration.

2. **Response structure:** Gemini's response object always has a `usage_metadata` attribute with `prompt_token_count`, `candidates_token_count`, and `total_token_count`, even on partial failures.

3. **System instruction format:** Passing `system_instruction` as a string to `GenerateContentConfig(system_instruction=...)` is the correct API pattern for the google-genai library version we're using.

4. **Error types:** The google-genai library raises standard Python exceptions (like `RuntimeError`) with status codes/messages, not custom exception types we need to import.

5. **Environment variable presence:** We assume `GEMINI_API_KEY` is in `.env` - if it's missing, genai.Client will fail with an auth error (which is appropriate behavior).

6. **Thread safety not required:** Since handler.py calls this function synchronously for each message, we don't need threading locks or async patterns.
