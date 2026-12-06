# Requirements - Module 3a: Expense Claims Tool

## Goal

Add a tool `get_my_expense_claims` to the MCP server that returns an employee's own expense claims as JSON. The tool enforces privacy: each employee sees only their own claims, never another employee's data.

## Functional Requirements

### FR1: Tool Declaration and Interface
The tool is declared with `@mcp.tool()` in `finnacle_mcp_server/server.py`. It has zero input parameters enforced by an empty Pydantic model, so the AI model has no way to specify an employee ID in the arguments.

**Test:** The test `test_the_tool_takes_no_inputs()` verifies that the tool's JSON schema has no properties.

### FR2: Identity from System, Not from Model
The tool reads who is asking from `ctx.request_context.meta.asker_id` using `getattr(ctx.request_context.meta, "asker_id", None)`. If `asker_id` is missing, the tool raises an error with the message "Cannot retrieve claims: asker not specified".

**Test:** The test `test_a_call_with_no_asker_is_refused()` calls the tool without meta and verifies it returns an error mentioning "asker".

### FR3: Return Only the Asker's Claims
The tool reads `data/expense_claims.csv` and returns only the rows where `employee_id` matches the asker's ID. If the asker has no claims (or the asker ID is unknown), the tool returns an empty list.

**Test:** 
- `test_an_employee_sees_only_their_own_claims()` verifies E017 sees only EXP-0033
- `test_an_unknown_employee_gets_no_claims()` verifies E999 gets an empty list

### FR4: Sort by Expense Date, Newest First
Claims are sorted by `expense_date` in descending order, so the most recent expense appears first in the list.

**Test:** `test_claims_come_newest_first()` verifies E012's claims are ordered ["EXP-0031", "EXP-0027"], which correspond to dates 2026-12-02 and 2026-11-20.

### FR5: Return All Fields in Correct Format
Each claim is returned as a JSON object with these eight fields, exactly as named in the CSV:
- `claim_id` (string, e.g. "EXP-0033")
- `employee_id` (string, e.g. "E017")
- `expense_date` (string, YYYY-MM-DD format, e.g. "2026-12-07")
- `vendor` (string, e.g. "The Bay Leaf")
- `category` (string, e.g. "client_entertainment")
- `amount` (number as it appears in CSV, e.g. 4200)
- `status` (string, e.g. "pending" or "approved")
- `decided_by` (string, may be empty)
- `submitted_on` (string, YYYY-MM-DD format, e.g. "2026-12-08")

**Test:** `test_each_claim_has_the_described_fields()` checks that E017's claim has all eight fields and that `expense_date` is formatted as "2026-12-07".

### FR6: AI Model Description
The tool's docstring describes for the AI model:
- What it returns (a list of the asker's expense claims)
- That it takes no input
- Each field and its format (dates as YYYY-MM-DD, amounts in rupees)
- That claims are sorted newest first

**Test:** Manual review during code generation; the model will read this when deciding whether to call the tool.

### FR7: Logging to Standard Error Only
All logging uses Python's `logging` module and goes to standard error. The tool never prints to standard output, which would break the MCP protocol.

**Test:** Manual verification during test run; if stdout is polluted, the MCP connection fails immediately.

## Guardrails: What Must Never Happen

### G1: Cross-Employee Data Leak
An employee must never see another employee's claims, regardless of how the AI model phrases the question or what arguments it tries to pass. This is enforced by:
- **Zero input parameters:** The tool accepts no arguments, so the model cannot specify an employee ID
- **System-sourced identity:** The asker ID comes from `ctx.request_context.meta`, which the model never sees or controls
- **Filter in code:** The CSV filter `employee_id == asker_id` runs in Python, not in model logic

**Test:** The entire test suite, especially `test_an_employee_sees_only_their_own_claims()`, verifies this. If E017 called the tool and saw E012's claims, the test fails.

### G2: Missing Asker Causes Error, Not Default Behavior
If `asker_id` is missing from the metadata (a system bug, not a user action), the tool must fail with a clear error. It must never default to returning all claims or guessing an identity.

**Test:** `test_a_call_with_no_asker_is_refused()` verifies this guardrail.

## Success Criteria

The module is complete when:

1. ✅ `uv run pytest tests/test_module3a.py` passes all tests
2. ✅ `uv run tools_check.py --as E017` prints one claim: EXP-0033
3. ✅ `uv run tools_check.py --as E012` prints two claims: EXP-0031 and EXP-0027
4. ✅ `uv run check.py` passes (existing desk functionality still works)
