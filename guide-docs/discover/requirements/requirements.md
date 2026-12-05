# Requirements - Module 2: RAG over the Finance Handbook

## Goal

Enable FinnacleDesk to answer Finance questions from the company handbook instead of from Gemini's training data. The desk must cite only rules it actually found, so the Finance team can verify every answer against the source documents.

## Functional Requirements

### FR1: Split handbook into searchable rules
The system extracts each rule from the handbook as one passage with:
- **rule_id**: the rule identifier (e.g., FIN-001)
- **title**: the rule's title (e.g., Meals)
- **text**: the rule's content, from the end of its heading to the start of the next heading, with leading/trailing whitespace stripped
- **full_content**: the text that gets embedded, formatted as `"{rule_id} {title}\n\n{text}"`

The handbook contains 12 rules. Each rule starts with a heading matching the pattern `### **RULE-ID Title**`.

**How tested:** Test verifies 12 rules are extracted, each with rule_id, title, text and full_content. FIN-001's text contains "2,500" (its content) but not "FIN-003" (the next rule).

### FR2: Find closest passages by meaning
Given a question, the system returns the TOP_K (5) handbook passages closest to it by semantic similarity:
- Each passage includes rule_id, title, text, source (from metadata), and **score**
- Score is calculated as `max(0, min(1, 1 - cosine_distance))` where cosine_distance comes from Chroma
- Passages are ordered best-match first (highest score to lowest)

The search uses embeddings: the question becomes a vector using Gemini's embedding model (task type RETRIEVAL_QUERY), and Chroma finds the closest passage vectors (which were embedded with task type RETRIEVAL_DOCUMENT).

**How tested:** Fake embedder and fake index verify that the closest passage comes first, all passages have scores in [0, 1], and they're sorted by score descending.

### FR3: Show only verified sources
The system extracts rule IDs from Gemini's reply and keeps only those that the search actually found:
- Scan the reply text for rule IDs matching the pattern `[A-Z]+-\d{3}`
- Return them in the order they first appear in the reply (left to right)
- Deduplicate: each rule ID appears at most once
- Filter: keep only rule IDs present in the search results

If Gemini mentions FIN-099 (a made-up rule) and FIN-001 (a real rule the search found), only FIN-001 is returned.

**How tested:** Test mocks the search to return FIN-001 and FIN-011. When the reply cites "FIN-099 and FIN-001", only FIN-001 appears in the citations list.

## Guardrails

### G1: No hallucinated sources
A rule ID that the search didn't find is **never** shown as a source, even if Gemini mentions it. The `found_rule_ids()` function filters out made-up IDs using plain Python logic (no AI call).

**How enforced:** `found_rule_ids(reply, passages)` extracts IDs from the reply, then keeps only those where `id in {p["rule_id"] for p in passages}`.

### G2: No given code changes
The given helpers remain unchanged: download, embedding, Chroma storage in `build_index.py`; `open_collection()` and `embed_question()` in `handbook_search.py`; `handler.py`; the locked test file.

**How enforced:** Code review before commit. Only `split_into_rules()`, `search()`, and `found_rule_ids()` are implemented.

### G3: Text boundaries prevent rule contamination
Each rule's text stops at the next rule's heading, so rules don't swallow each other's content. The last rule (AUTO-001) runs to the end of the handbook text.

**How enforced:** `split_into_rules()` finds all headings with `RULE_ID_PATTERN.finditer()`, then slices text between consecutive matches. Test verifies FIN-001's text doesn't contain "FIN-003".

## Testing Strategy

1. **Unit tests (locked)**: `tests/test_module2.py` uses the saved handbook, fake embedder, and ephemeral Chroma collection. No API key needed. All tests must pass.

2. **Index build**: `uv run build_index.py` must end with "Rules indexed: 12".

3. **End-to-end (via ask.py)**: 
   - Meal question cites FIN-001
   - Made-up rule FIN-099 never appears as a source
   
4. **Code quality**: `uv run check.py` passes every line.

5. **Live test (optional)**: Marked with `@pytest.mark.live`, runs only when `RUN_LIVE=1`, uses real index and API key.
