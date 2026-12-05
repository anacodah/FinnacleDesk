# Requirements Verification Questions - Module 2

## Question 1: Rule text boundaries
When extracting each rule's text, should we include the rule's heading line (e.g., "### FIN-001 Meals") in the text field, or only the content that comes after it?

**Options:**
- A. Include the heading in the text field
- B. Exclude the heading from the text field (only the content after)
- C. Include the heading but strip the markdown symbols (###)
- D. Other (please describe)

**Recommended:** B - The heading is already captured in rule_id and title. The text field should contain only the rule's content paragraph, and full_content combines them as `f"{rule_id} {title}\n\n{text}"`.

[Answer]: B

---

## Question 2: Score clamping
Chroma returns cosine distance, and we calculate score as `1 - distance`. In theory, cosine distance should be [0, 2], but in practice with normalized vectors it's [0, 2]. Should we clamp negative scores to 0, or can we assume Chroma always returns valid [0, 1] distances?

**Options:**
- A. Trust Chroma always gives [0, 1] distances, no clamping needed
- B. Use `max(0, 1 - distance)` to handle any negative scores
- C. Use `max(0, min(1, 1 - distance))` to clamp both ends
- D. Other (please describe)

**Recommended:** C - Defensive programming. Clamp to [0, 1] to handle any edge cases, even if unlikely.

[Answer]: C

---

## Question 3: Rule ID extraction order
When finding rule IDs in Gemini's reply, should we return them in the order they first appear in the reply text (scanning left to right), or preserve any other ordering?

**Options:**
- A. First appearance order in the reply (left to right scan)
- B. Order by the passage's search score (highest score first)
- C. Alphabetical order of rule IDs
- D. Other (please describe)

**Recommended:** A - The requirement says "in the order the reply first names them", which means the order they appear when reading the reply text.

[Answer]:  A

---

## Question 4: Duplicate rule IDs in reply
If the reply mentions the same rule ID multiple times (e.g., "FIN-001 says X. Also see FIN-001 for Y."), should we return it once or multiple times in the found_rule_ids list?

**Options:**
- A. Return each rule ID only once (deduplicate)
- B. Return it every time it appears in the reply
- C. Return it once, but count how many times it appeared
- D. Other (please describe)

**Recommended:** A - Sources lists typically show unique citations. Return each rule ID once at the position of its first mention.

[Answer]: A

---

## Question 5: Whitespace and rule boundaries
When a rule's text is extracted, should we strip leading/trailing whitespace, and should we preserve blank lines within the rule's content?

**Options:**
- A. Strip leading/trailing spaces and blank lines, normalize internal whitespace
- B. Strip only leading/trailing whitespace, preserve internal structure
- C. Keep all whitespace exactly as in the markdown
- D. Other (please describe)

**Recommended:** B - Strip leading/trailing whitespace from each rule's text (`.strip()`), but preserve the internal structure including blank lines since they may be meaningful in the handbook formatting.

[Answer]: B

---

## Question 6: Handling last rule in handbook
The last rule in the handbook (AUTO-001) has no "next heading" after it. Should its text run to the end of the file, or stop at some other marker?

**Options:**
- A. Run to the absolute end of the file
- B. Stop at the "How to claim" section (the last h2 heading)
- C. Stop at the first blank line after the rule
- D. Other (please describe)

**Recommended:** A - The requirement says "runs from the end of its heading to the start of the next heading", and for the last rule, there is no next heading, so it goes to the end of the handbook text.

[Answer]: A

---

## Assumptions

Based on the given files and tests, I am making these assumptions:

1. **Handbook structure is stable**: The handbook always uses `### **RULE-ID Title**` format for rule headings, matching `RULE_ID_PATTERN`.

2. **TOP_K is sufficient**: The constant `TOP_K = 5` in handbook_search.py is the right number of passages to return; we don't need to make it configurable.

3. **Chroma collection exists**: The `search()` function assumes the collection exists. If it doesn't, the calling code (handler.py) handles the error.

4. **Empty results are allowed**: If Chroma returns fewer than TOP_K results, we return whatever we got (the tests don't specify minimum results).

5. **Rule IDs follow pattern**: All rule IDs in the handbook match the pattern `[A-Z]+-\d{3}` (capital letters, hyphen, three digits).

6. **Case sensitivity**: Rule ID matching is case-sensitive (FIN-001 ≠ fin-001).
