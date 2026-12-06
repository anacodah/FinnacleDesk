# Execution Plan - Module 3a: Expense Claims Tool

## Files to Change

### 1. `finnacle_mcp_server/server.py`
**What:** Add the `get_my_expense_claims` tool after the existing `search_handbook` tool.

**Why:** This is where all MCP tools live. The existing `search_handbook` tool shows the pattern to follow.

**Changes:**
- Add an empty Pydantic model `GetMyExpenseClaimsInput` with no fields (enforces zero parameters)
- Add the `@mcp.tool()` decorated function `get_my_expense_claims` with signature `(ctx: Context) -> str`
- Read `asker_id` using `asker_id_from(ctx)` helper (already defined in the file)
- Raise ValueError if `asker_id` is None with message "Cannot retrieve claims: asker not specified"
- Read `data/expense_claims.csv` using Python's `csv.DictReader`
- Filter rows where `employee_id` equals `asker_id`
- Sort by `expense_date` descending (newest first)
- Return JSON string with all eight fields per claim

## Tests to Run

### 1. `uv run pytest tests/test_module3a.py`
Tests all requirements:
- Tool exists and is registered
- E017 sees only EXP-0033
- E012 sees only their two claims in correct order
- Each claim has all eight fields in correct format
- Tool schema shows zero inputs
- Call without asker_id fails with appropriate error
- Unknown employee (E999) gets empty list

### 2. `uv run tools_check.py --as E017`
Manual check that E017 sees only their claim (EXP-0033)

### 3. `uv run tools_check.py --as E012`
Manual check that E012 sees only their claims (EXP-0031, EXP-0027)

### 4. `uv run check.py`
Verify that existing desk functionality (chat page, Gemini, handbook search) still works

## What Will NOT Be Done

- **No changes to `mcp_runtime.py`**: It already passes `asker_id` in meta correctly
- **No changes to `tests/test_module3a.py`**: The test file is locked
- **No changes to data files**: `data/expense_claims.csv` and `data/employees.csv` are given
- **No changes to `handler.py`**: The agent that calls this tool comes in module 3b
- **No employee validation**: We don't check if the asker exists in `employees.csv`; unknown IDs simply get an empty list
- **No pagination**: All claims are returned in one response
- **No caching**: Each call reads the CSV fresh (acceptable for a learning module with small data)

## Summary

This is a one-file change: add approximately 30 lines to `server.py` following the existing `search_handbook` pattern. The tool enforces privacy by accepting zero inputs and reading identity from system metadata only.
