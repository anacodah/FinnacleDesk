# Requirements Verification Questions - Module 3a

## Question 1: Date format in the CSV
The expense_claims.csv has dates like "2026-11-28". Should the tool return them in this exact format (YYYY-MM-DD), or transform them in any way?

A. Return as YYYY-MM-DD exactly as stored in the CSV
B. Convert to a different format (please specify)
C. Return as ISO 8601 datetime with time
D. Other (please describe)

**Recommended:** A
**Reason:** The CSV already uses YYYY-MM-DD, the success criteria specify this format, and it matches the test expectation.

[Answer]: A


## Question 2: Sorting "newest first"
The CSV has two date fields: `expense_date` (when the expense happened) and `submitted_on` (when the claim was filed). Which date determines "newest first"?

A. Sort by expense_date descending
B. Sort by submitted_on descending
C. Sort by claim_id descending (assuming higher IDs are newer)
D. Other (please describe)

**Recommended:** A
**Reason:** "Expense date" is the natural meaning of "newest" for a claim, and it's what an employee would typically care about.

[Answer]:A


## Question 3: Return format for amounts
The CSV shows amounts as plain numbers (e.g., 650, 4200). Should the tool return them as:

A. Integers (650, 4200)
B. Floats with two decimal places (650.00, 4200.00)
C. Plain numbers as they appear in the CSV
D. Other (please describe)

**Recommended:** C
**Reason:** The CSV has integers; return them as-is unless there's a business reason to add decimals.

[Answer]:C


## Question 4: Error message when asker_id is missing
When the tool is called without an asker_id in the meta, what should the error message say?

A. "Missing asker_id in request metadata"
B. "Authentication required: no asker identified"
C. "Cannot retrieve claims: asker not specified"
D. Other (please describe)

**Recommended:** C
**Reason:** It's clear and doesn't expose technical details like "metadata" to the AI model.

[Answer]: C


## Question 5: Handling unknown employee IDs
If the asker_id is "E999" (not in employees.csv), should the tool:

A. Return an empty list (no claims found)
B. Raise an error saying the employee doesn't exist
C. Log a warning and return an empty list
D. Other (please describe)

**Recommended:** A
**Reason:** The test expects an empty list for E999. It's simpler and safer than checking employee existence.

[Answer]: A


## Question 6: CSV parsing and file location
The data files are in `data/expense_claims.csv` and `data/employees.csv`. Should the tool:

A. Read from these paths relative to the project root
B. Use an environment variable for the data directory
C. Accept the file path as a configuration parameter
D. Other (please describe)

**Recommended:** A
**Reason:** The paths are fixed for this learning module, and other code (like the handbook) uses fixed paths too.

[Answer]: A


## Assumptions

I'm making these assumptions unless you tell me otherwise:

1. **CSV structure is stable**: The column names and order in expense_claims.csv won't change during development.

2. **No data validation needed beyond privacy**: The tool doesn't need to validate that amounts are positive, dates are valid, or statuses are from a known set. The CSV data is trusted.

3. **All fields are always present**: Every row in the CSV has all eight fields (claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on). No need to handle missing values.

4. **Standard error for all logging**: Since the MCP server uses stdout for the protocol, all logging must go to stderr using Python's logging module.

5. **The tool description is for the AI model only**: Humans will read the code and tests; the docstring should tell the model what it needs to know to use the tool correctly.

6. **No pagination needed**: An employee typically won't have hundreds of claims, so returning all claims in one response is acceptable.

7. Use Python's csv reader.
