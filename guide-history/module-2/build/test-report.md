# Module 2: Test Report

## Summary
All three functions implemented successfully. All tests pass, index builds correctly, CLI integration works as expected, and all code quality checks pass.

---

## Unit Tests (pytest)

**Command:** `uv run pytest tests/test_module2.py -v`

**Result:**
```
======================== 6 passed, 1 skipped in 2.56s =========================
```

All 6 tests passed:
- ✓ `test_the_handbook_splits_into_its_12_rules` - Verified 12 rules extracted with valid IDs
- ✓ `test_each_rule_has_its_id_title_and_text` - Verified FIN-001 has correct boundaries
- ✓ `test_the_closest_rule_comes_first` - Verified best match comes first with score > 0.99
- ✓ `test_passages_are_best_first_with_all_their_fields` - Verified scores descending, all fields present
- ✓ `test_only_rule_ids_the_search_found_are_kept` - Verified FIN-099 filtered out
- ✓ `test_a_made_up_rule_is_never_shown_as_a_source` - Verified handler integration

The live test was skipped as expected (requires RUN_LIVE=1).

---

## Index Building

**Command:** `uv run build_index.py`

**Key Output:**
```
2026-12-05 22:51:34,211 - __main__ - INFO - ============================================================
2026-12-05 22:51:34,211 - __main__ - INFO - ✓ Index building complete!
2026-12-05 22:51:34,211 - __main__ - INFO -   - Handbook: handbook\finance-policy.md
2026-12-05 22:51:34,211 - __main__ - INFO -   - Index: chroma_data/
2026-12-05 22:51:34,211 - __main__ - INFO -   - Rules indexed: 12
2026-12-05 22:51:34,211 - __main__ - INFO - ============================================================
```

**Verification:** The handbook was downloaded, cleaned, split into 12 rules, embedded with Gemini, and stored in ChromaDB. The final line confirms "Rules indexed: 12".

---

## CLI Integration Tests

### Test 1: Valid rule question

**Command:** `uv run ask.py "What is my meal limit?" --as E012`

**Result:** SUCCESS - FIN-001 cited correctly

**Key Output:**
```json
{
  "reply": "Your meal limit depends on your grade, as set out in HR-017 (FIN-001):\n\n* **Grade 1:** ₹1,500 per meal\n* **Grade 2:** ₹2,000 per meal\n* **Grade 3:** ₹2,500 per meal\n\n(Note: These limits apply to the whole bill for a meal during business travel or a working day spent on client work for FinWorks staff only. If a client eats with you, it is considered client entertainment under FIN-007, not a meal.)",
  "citations": [
    {
      "id": "FIN-001",
      "title": "Meals",
      "text": "...",
      "source": "FinWorks Finance Policy",
      "score": 0.72
    }
  ],
  "confidence": {
    "level": "verified",
    "score": 0.72
  }
}
```

**Verification:** 
- The reply mentions FIN-001, HR-017, and FIN-007
- Citations list includes only FIN-001 (the only one found in top 5 search results)
- Confidence level is "verified" with score 0.72

---

### Test 2: Non-existent rule question

**Command:** `uv run ask.py "What does rule FIN-099 say?" --as E012`

**Result:** SUCCESS - FIN-099 NOT cited (as expected)

**Key Output:**
```json
{
  "reply": "The handbook passages provided do not cover rule FIN-099. If you have questions about this, please ask the Finance team.",
  "confidence": {
    "level": "unsure",
    "score": 0.75,
    "note": "The answer cites no handbook rule."
  }
}
```

**Verification:**
- No citations field present (no rules cited)
- Confidence level is "unsure" because no rule was cited
- Gemini correctly responded that FIN-099 is not covered
- FIN-099 was successfully filtered out by `found_rule_ids()`

---

## Code Quality Checks

**Command:** `uv run check.py`

**Result:**
```
============================================================
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
============================================================
```

All checks passed:
- ✓ All .env settings have values
- ✓ GET / returns the chat page
- ✓ GET /api/employees returns staff list
- ✓ POST /api/chat returns reply, steps, usage
- ✓ Gemini answers test question
- ✓ LangSmith tracing is configured
- ✓ handle() returns a reply
- ✓ Handbook index exists

---

## Implementation Details

### What was implemented:

1. **`split_into_rules()` in build_index.py** (lines 54-85)
   - Uses `RULE_ID_PATTERN.finditer()` to find all rule headings
   - Extracts rule_id and title from regex groups
   - Calculates text boundaries (end of heading to start of next heading)
   - Builds full_content as `"{rule_id} {title}\n\n{text}"`
   - Returns list of dicts with all required fields

2. **`search()` in handbook_search.py** (lines 54-87)
   - Calls `embed_question()` to get query vector
   - Calls `open_collection()` to get ChromaDB collection
   - Queries with `collection.query()` for TOP_K results
   - Extracts parallel lists (ids, distances, metadatas)
   - Calculates score as `max(0, min(1, 1 - distance))` to clamp to [0, 1]
   - Builds passage dicts with all required fields
   - Returns passages in best-first order

3. **`found_rule_ids()` in handbook_search.py** (lines 90-105)
   - Builds set of found rule IDs from passages
   - Uses `RULE_ID.findall()` to extract IDs from reply (word boundaries)
   - Filters to keep only IDs in found set
   - Preserves order from reply, removes duplicates with seen set
   - Returns filtered list

### Design choices explained:

- **Score clamping:** Used `max(0, min(1, ...))` to guarantee [0, 1] range even with numerical precision issues
- **Word boundaries:** Used `\b[A-Z]+-\d{3}\b` pattern to match rule IDs without catching fragments
- **Order preservation:** Kept rule IDs in reply order to match narrative flow
- **Duplicate handling:** Used seen set to avoid showing same rule ID multiple times in citations
- **Text boundaries:** Rule text runs from end of heading to start of next heading, ensuring no overlap

---

## Conclusion

Module 2 is complete. All success criteria met:
1. ✓ All unit tests pass
2. ✓ Index builds with 12 rules
3. ✓ CLI correctly cites FIN-001 for meal question
4. ✓ CLI correctly excludes FIN-099 (non-existent rule)
5. ✓ All code quality checks pass
