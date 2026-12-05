# Code Generation Plan - Module 2

## Step 1: Implement split_into_rules() in build_index.py
- [x] Import re module (already imported)
- [x] Use `RULE_ID_PATTERN.finditer(text)` to find all rule headings with their positions
- [x] Convert matches to a list to access positions
- [x] Loop through matches, extracting rule_id (group 1) and title (group 2)
- [x] For each rule, slice text from end of heading line to start of next heading (or end of text)
- [x] Strip leading/trailing whitespace from extracted text
- [x] Build full_content as `f"{rule_id} {title}\n\n{text}"`
- [x] Append dict with rule_id, title, text, full_content to results list
- [x] Return the list

## Step 2: Run split tests
- [x] Run `uv run pytest tests/test_module2.py::test_the_handbook_splits_into_its_12_rules -v`
- [x] Run `uv run pytest tests/test_module2.py::test_each_rule_has_its_id_title_and_text -v`
- [x] Verify both tests pass

## Step 3: Implement search() in handbook_search.py
- [x] Call `embed_question(question)` to get the query embedding vector
- [x] Call `open_collection()` to get the Chroma collection
- [x] Use `collection.query(query_embeddings=[embedding], n_results=TOP_K)` to search
- [x] Extract ids, distances, and metadatas from the query result
- [x] Loop through results, building a dict for each passage:
  - [x] Extract rule_id, title, text, source from metadata
  - [x] Calculate score as `max(0, min(1, 1 - distance))` to clamp to [0, 1]
  - [x] Add score to the dict
- [x] Return the list of passage dicts (already sorted by Chroma, best first)

## Step 4: Run search tests
- [x] Run `uv run pytest tests/test_module2.py::test_the_closest_rule_comes_first -v`
- [x] Run `uv run pytest tests/test_module2.py::test_passages_are_best_first_with_all_their_fields -v`
- [x] Verify both tests pass

## Step 5: Implement found_rule_ids() in handbook_search.py
- [x] Use `RULE_ID.findall(reply)` to extract all rule IDs from the reply text
- [x] Build a set of valid rule IDs: `valid_ids = {p["rule_id"] for p in passages}`
- [x] Create empty result list and seen set for deduplication
- [x] Loop through found IDs in order:
  - [x] If ID is in valid_ids and not in seen, add to result and mark as seen
- [x] Return the filtered, deduplicated list

## Step 6: Run all unit tests
- [x] Run `uv run pytest tests/test_module2.py -v` (excluding live test)
- [x] Verify all tests pass
- [x] Check that test output shows 6 passed, 1 skipped

## Step 7: Build the index
- [x] Run `uv run build_index.py`
- [x] Verify it ends with "Rules indexed: 12"
- [x] Confirm chroma_data/ directory was created

## Step 8: Test end-to-end with ask.py
- [x] Run `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify the reply cites FIN-001
- [x] Verify citations list shows only FIN-001 (or other rules the reply actually mentions)
- [x] Run `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [x] Verify no citation appears for FIN-099 (made-up rule)

## Step 9: Run code quality checks
- [x] Run `uv run check.py`
- [x] Verify all checks pass
- [x] Fix any linting or formatting issues if needed
