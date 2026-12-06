# Code Generation Plan - Module 3a: Expense Claims Tool

## Steps

### 1. ☑ Add the empty input model
Add a Pydantic `BaseModel` class named `GetMyExpenseClaimsInput` with no fields, right before the tool function. This enforces that the tool accepts zero arguments.

**Location:** In `finnacle_mcp_server/server.py`, after the `SearchHandbookInput` model and before the new tool function.

**Why:** The Pydantic model validates inputs. An empty model means the AI model cannot pass any arguments, so it has no way to specify an employee ID.

---

### 2. ☑ Add the tool function signature and decorator
Add the tool function with:
- `@mcp.tool()` decorator (registers it with the MCP server)
- Function name: `get_my_expense_claims`
- Parameters: `ctx: Context` only (no other parameters)
- Return type: `str` (JSON string)
- Docstring for the AI model describing what it returns, the fields, and that it takes no input

**Location:** In `finnacle_mcp_server/server.py`, at the end of the file after the comment "Module 3a: add the get_my_expense_claims tool below this line."

**Why:** The `@mcp.tool()` decorator makes this function available as a tool. The docstring is what the AI model reads to decide when to call the tool.

---

### 3. ☑ Read and validate the asker_id
Inside the function:
- Call `asker_id_from(ctx)` to get who is asking
- If it's `None`, raise `ValueError("Cannot retrieve claims: asker not specified")`
- Log the call to stderr: `logger.info("get_my_expense_claims called by %s", asker_id)`

**Why:** This enforces guardrail G2 (missing asker causes error) and provides visibility for debugging.

---

### 4. ☑ Read and parse the CSV file
- Import `csv` at the top of the file
- Construct the path: `Path(__file__).parent.parent / "data" / "expense_claims.csv"`
- Open the file and read it with `csv.DictReader`
- Read all rows into a list

**Why:** `csv.DictReader` gives us each row as a dictionary with column names as keys, matching the CSV header.

---

### 5. ☑ Filter claims by employee_id
Filter the list to keep only rows where `row["employee_id"] == asker_id`.

**Why:** This enforces guardrail G1 (employees see only their own claims). The filter runs in Python code, not in AI logic.

---

### 6. ☑ Sort claims by expense_date descending
Sort the filtered list by `row["expense_date"]` in descending order (newest first).

**Why:** Requirement FR4 says claims come newest first, sorted by expense date.

---

### 7. ☑ Build the response list
For each filtered and sorted row, create a dictionary with all eight fields:
- `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, `submitted_on`
- Convert `amount` to int: `int(row["amount"])`
- Keep dates as strings in YYYY-MM-DD format (they're already strings from the CSV)

**Why:** Requirement FR5 specifies all eight fields. Amounts are integers in the CSV, so we convert them from strings.

---

### 8. ☑ Return JSON
Use `json.dumps(claims_list, ensure_ascii=False)` to return the claims as a JSON string.

**Why:** The MCP protocol expects tools to return strings. `ensure_ascii=False` allows proper rendering of any unicode characters.

---

### 9. ☑ Run the tests
Run `uv run pytest tests/test_module3a.py` and verify all tests pass.

**Why:** The tests verify all requirements and guardrails.

---

### 10. ☑ Run the manual checks
- `uv run tools_check.py --as E017` (should show EXP-0033)
- `uv run tools_check.py --as E012` (should show EXP-0031 and EXP-0027)

**Why:** Visual confirmation that the tool works as expected from a user's perspective.

---

### 11. ☑ Run the desk verification
Run `uv run check.py` to verify existing functionality still works.

**Why:** Ensures we didn't break anything.

---

## Implementation Notes

**Import statements needed:**
- `csv` (standard library, add to imports at top)
- `Path` from `pathlib` (may already be imported; check first)

**Pattern to follow:**
The existing `search_handbook` tool shows:
- How to use `@mcp.tool()` decorator
- How to write a docstring for the AI model
- How to call `asker_id_from(ctx)` and log it
- How to return JSON with `json.dumps(..., ensure_ascii=False)`

**No new dependencies:**
All required libraries (`csv`, `json`, `pathlib`, `logging`) are in Python's standard library.
