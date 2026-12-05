# Test Report - Module 2

## Unit Tests (tests/test_module2.py)

**Command:** `uv run pytest tests/test_module2.py -v`

**Result:** ✅ All tests passed

```
============================= test session starts =============================
platform win32 -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Users\redek\Workspaces\FinnacleDesk
configfile: pyproject.toml
plugins: anyio-4.16.0, langsmith-0.15.1
collecting ... collecting 7 items                                                             
collected 7 items                                                              
tests\test_module2.py ......s                                            [100%]
======================== 6 passed, 1 skipped in 1.40s =========================
```

**Summary:** 6 passed, 1 skipped (live test). All unit tests pass using fake embeddings and ephemeral Chroma collection.

---

## Index Build (build_index.py)

**Command:** `uv run build_index.py`

**Result:** ✅ Success - 12 rules indexed

**Key output:**
```
============================================================
✓ Index building complete!
  - Handbook: handbook\finance-policy.md
  - Index: chroma_data/
  - Rules indexed: 12
============================================================
```

The handbook was downloaded, cleaned, split into 12 rules, embedded using Gemini, and stored in ChromaDB with cosine distance metric.

---

## End-to-End Tests (ask.py)

### Test 1: Real rule citation (FIN-001)

**Command:** `uv run ask.py "What is my meal limit?" --as E012`

**Result:** ✅ Correctly cites FIN-001

**Reply:**
> Your meal limit depends on your grade, as set out in HR-017 (FIN-001):
> * **Grade 1:** ₹1,500 per meal
> * **Grade 2:** ₹2,000 per meal
> * **Grade 3:** ₹2,500 per meal

**Citations:** Only FIN-001 appears in the citations list.

**Confidence:** verified (score: 0.72)

---

### Test 2: Made-up rule (FIN-099)

**Command:** `uv run ask.py "What does rule FIN-099 say?" --as E012`

**Result:** ✅ No citation for FIN-099

**Reply:**
> The handbook passages provided do not cover rule FIN-099. Please ask the Finance team for assistance regarding this rule.

**Citations:** None (empty citations list)

**Confidence:** unsure (score: 0.75, note: "The answer cites no handbook rule.")

This confirms that made-up rule IDs are never shown as sources.

---

## Code Quality Checks (check.py)

**Command:** `uv run check.py`

**Result:** ✅ All checks passed (8/8)

```
============================================================
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

All system checks pass:
- Environment configuration
- HTTP endpoints (/, /api/employees, /api/chat)
- Gemini API connectivity
- LangSmith tracing
- Handler function
- Handbook index existence

---

## Summary

All requirements met:
1. ✅ Handbook splits into 12 rules with rule_id, title, text, and full_content
2. ✅ Search returns closest passages by semantic similarity with scores [0, 1]
3. ✅ Only rule IDs the search found are shown as sources (FIN-099 filtered out)

All success criteria verified:
1. ✅ Unit tests pass (6 passed, 1 skipped)
2. ✅ Index build ends with "Rules indexed: 12"
3. ✅ Meal question cites FIN-001 only
4. ✅ FIN-099 has no citation
5. ✅ check.py passes every line (8/8)
