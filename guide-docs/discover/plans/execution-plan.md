# Execution Plan - Module 2

## Files to Change

### 1. `build_index.py`
**Function to implement:** `split_into_rules(text: str) -> list[dict]`

**What it does:** Parse the cleaned handbook markdown and extract each rule as a separate passage.

**How it works:**
- Use `RULE_ID_PATTERN.finditer(text)` to find all rule headings (e.g., "### **FIN-001 Meals**")
- For each match, extract rule_id (group 1) and title (group 2)
- Extract text from the end of this heading to the start of the next heading (or end of file for the last rule)
- Strip leading/trailing whitespace from the text
- Build full_content as `f"{rule_id} {title}\n\n{text}"`
- Return a list of dicts, each with: rule_id, title, text, full_content

**Edge cases:**
- Last rule (AUTO-001) runs to end of file
- Empty rules (if any) still get extracted with empty text
- Preserve internal structure (blank lines) within each rule's text

### 2. `handbook_search.py`
**Functions to implement:** `search(question: str) -> List[dict]` and `found_rule_ids(reply: str, passages: List[dict]) -> List[str]`

#### `search(question: str)`
**What it does:** Find the TOP_K closest handbook passages to the question.

**How it works:**
- Call `embed_question(question)` to get the question's embedding vector
- Call `open_collection()` to get the Chroma collection
- Use `collection.query(query_embeddings=[embedding], n_results=TOP_K)` to find closest passages
- For each result, extract metadata and calculate score as `max(0, min(1, 1 - distance))`
- Build a list of dicts with rule_id, title, text, source, and score
- Return sorted by score descending (best first)

**Edge cases:**
- Clamp scores to [0, 1] range
- Handle fewer than TOP_K results (return whatever Chroma returns)

#### `found_rule_ids(reply: str, passages: List[dict])`
**What it does:** Extract rule IDs from Gemini's reply that the search actually found.

**How it works:**
- Use `RULE_ID.findall(reply)` to find all rule IDs in the reply text
- Build a set of valid rule IDs from passages: `{p["rule_id"] for p in passages}`
- Scan through found IDs in order, keeping only those in the valid set
- Deduplicate: track seen IDs, add each only once at first mention
- Return the filtered list in first-appearance order

**Edge cases:**
- Reply mentions no rule IDs: return empty list
- Reply mentions only made-up IDs: return empty list
- Same ID mentioned multiple times: return once

## Tests to Write

No new test files needed. All requirements are covered by the locked `tests/test_module2.py`:
- `test_the_handbook_splits_into_its_12_rules()` tests split_into_rules
- `test_each_rule_has_its_id_title_and_text()` tests rule structure
- `test_the_closest_rule_comes_first()` tests search ordering and scoring
- `test_passages_are_best_first_with_all_their_fields()` tests search output
- `test_only_rule_ids_the_search_found_are_kept()` tests found_rule_ids filtering
- `test_a_made_up_rule_is_never_shown_as_a_source()` tests end-to-end integration

The live test (`test_live_the_meal_question_finds_fin_001`) will verify with the real index.

## What We Will Not Do

- **Not changing given code:** No modifications to download, embedding, Chroma storage, handler.py, main.py, or ui/
- **Not adding configuration:** TOP_K stays at 5, no new settings
- **Not changing test file:** tests/test_module2.py is locked
- **Not adding logging:** The existing logger setup is sufficient
- **Not optimizing embeddings:** Using Gemini embedding model as-is
- **Not caching:** No search result caching (out of scope for Module 2)
- **Not handling conversation history:** Module 2 is stateless search (history comes later)

## Implementation Order

1. Implement `split_into_rules()` in build_index.py
2. Run the split tests to verify rule extraction
3. Implement `search()` in handbook_search.py
4. Run the search tests to verify scoring and ordering
5. Implement `found_rule_ids()` in handbook_search.py
6. Run all tests in test_module2.py
7. Build the index with `uv run build_index.py`
8. Test end-to-end with ask.py
9. Run check.py for code quality
