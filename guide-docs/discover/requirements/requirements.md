# Requirements - Module 1: The Gemini Call

## Goal
Implement `call_gemini(message_text, system_instruction)` to send questions to Google's Gemini API and return answers with accurate token counts (input, output, total). The function must handle transient failures with automatic retries and report timing to help monitor costs and latency.

## Functional Requirements

### FR1: Send message to Gemini and return the answer
**What:** Call Gemini's API with the user's message text and a system instruction that sets the assistant's behavior.

**How:** Use `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))` to create a client, then call `client.models.generate_content()` with:
- `model=MODEL_NAME` (the constant already defined)
- `contents=message_text` (the user's question)
- `config=types.GenerateContentConfig(system_instruction=system_instruction)` (the desk's persona)

**Return:** A dict with three keys:
- `reply`: the text from the response (empty string if the response has no text)
- `usage_metadata`: a dict with `input_tokens`, `output_tokens`, `total_tokens` read from the response's `usage_metadata` attributes (`prompt_token_count`, `candidates_token_count`, `total_token_count`)
- `duration`: the number of seconds the call took, including any retries

**Test:** `tests/test_module1.py::test_it_returns_the_answer` checks that the reply comes through, and `test_it_returns_the_real_token_counts` verifies the token counts are read from the response, not invented.

### FR2: Retry transient failures automatically
**What:** When a call fails with a transient error (network timeout, 503 overload, 429 rate limit), try again up to 3 times total, waiting longer between each attempt. Fail immediately on non-transient errors like authentication (401) or bad requests (400).

**How:** Use tenacity's `@retry` decorator on an internal helper function with:
- `stop=stop_after_attempt(3)` (3 attempts total)
- `wait=wait_exponential(multiplier=1, min=1, max=4)` (wait 1s, then 2s, then 4s)
- Retry only on transient errors; let auth/validation errors raise immediately

**Failure behavior:** After 3 failed attempts, raise `GeminiAPIError` with a short message like "Failed to reach Gemini after 3 attempts".

**Test:** `tests/test_module1.py::test_a_failure_is_retried` verifies that one failure triggers a second attempt, and `test_it_gives_up_after_three_attempts` confirms that 3 consecutive failures result in `GeminiAPIError` with exactly 3 call attempts.

### FR3: Measure total duration including retries
**What:** Track how long the entire operation takes from start to finish, including all retry attempts and waits, to show real user-facing latency.

**How:** Record `time.time()` before the first attempt and after the final result (success or failure), then calculate `end - start`.

**Test:** `tests/test_module1.py::test_it_reports_how_long_the_call_took` checks that `duration` is a non-negative number.

### FR4: Preserve LangSmith tracing
**What:** Keep the existing `@traceable` decorator line unchanged so LangSmith receives the model name, token counts, and cost for each call.

**How:** Don't modify the `@traceable(run_type="llm", ...)` line. The decorator reads `usage_metadata` from the returned dict automatically.

**Test:** Visual inspection that the `@traceable` line remains unchanged, and LangSmith dashboard shows traced calls with token counts when running live tests.

## Guardrails

### G1: API key security
**What must never happen:** The Gemini API key must never be printed to logs, written to any file, or exposed in error messages.

**How enforced:** 
- Read the key only via `os.getenv("GEMINI_API_KEY")`
- Use the existing `logging.getLogger(__name__)` which is already configured
- No logging inside `call_gemini()` itself (per Q6 answer: stay silent)
- Error messages contain only generic failure info, not keys or request details

**Test:** 
- Manual review: the key check at Finish runs `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` and finds nothing
- Code review: no print statements, no file writes, no key in exception messages

### G2: Token count accuracy
**What must never happen:** Token counts must never be estimated, rounded, or invented. LangSmith's cost calculations depend on these exact numbers.

**How enforced:**
- Always read `prompt_token_count`, `candidates_token_count`, `total_token_count` directly from `response.usage_metadata`
- Return these values unchanged in the `usage_metadata` dict
- If a response somehow lacks usage_metadata (unexpected), let the code fail rather than guessing

**Test:** `tests/test_module1.py::test_it_returns_the_real_token_counts` checks that the returned counts match the fake response's exact values (12, 5, 17), and includes an assertion message: "Read the counts from the response's usage_metadata; never make them up."

### G3: Respect given code
**What must never happen:** Don't modify `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, or the locked test file `tests/test_module1.py`. Don't change library versions in `pyproject.toml`. Don't modify the `@traceable` line, `MODEL_NAME`, `GeminiAPIError` class, or imports in `gemini_client.py`.

**How enforced:** Only add code to the body of `call_gemini()` function. Everything else stays as-is.

**Test:** 
- Checklist item in Execution Plan stage: "Only `gemini_client.py` changes"
- `git diff` at Code and Test Run stage shows modifications only within `call_gemini()` function body

## Summary
This module adds one function body to make FinnacleDesk talk to Gemini reliably, retry when Gemini is busy, and report accurate token usage for cost tracking. The key stays secret, the numbers stay accurate, and the existing infrastructure stays unchanged.
