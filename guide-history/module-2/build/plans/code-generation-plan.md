# Module 2: Code Generation Plan

This plan fills three functions in order, testing each before moving to the next.

---

## Step 1: Implement `split_into_rules()` in `build_index.py`
- [x] Read the current `build_index.py` to understand the context and imports
- [x] Implement the function:
  - Use `RULE_ID_PATTERN.finditer(text)` to find all rule headings
  - Build a list to collect matches with their positions
  - For each match, extract `rule_id` (group 1) and `title` (group 2)
  - Calculate text start (end of current heading line) and text end (start of next heading or end of document)
  - Extract and strip the text between headings
  - Build `full_content` as `f"{rule_id} {title}\n\n{text}"`
  - Append dict with `rule_id`, `title`, `text`, `full_content` to results list
  - Return the results list
- [x] Run the split test: `uv run pytest tests/test_module2.py::test_the_handbook_splits_into_its_12_rules -v`
- [x] Run the boundary test: `uv run pytest tests/test_module2.py::test_each_rule_has_its_id_title_and_text -v`

---

## Step 2: Implement `search()` in `handbook_search.py`
- [x] Read the current `handbook_search.py` to understand the given helpers
- [x] Implement the function:
  - Call `embed_question(question)` to get the query vector
  - Call `open_collection()` to get the ChromaDB collection
  - Query with `collection.query(query_embeddings=[embedding], n_results=TOP_K)`
  - Extract the query results (ids, distances, metadatas are parallel lists)
  - Build a list of passage dicts, iterating through the results
  - For each result at index i:
    - Get metadata from `metadatas[0][i]` (Chroma returns nested lists)
    - Calculate score as `max(0, min(1, 1 - distances[0][i]))`
    - Build dict with `rule_id`, `title`, `text`, `source` from metadata, plus `score`
  - Return the list (already in best-first order from Chroma)
- [x] Run the closest match test: `uv run pytest tests/test_module2.py::test_the_closest_rule_comes_first -v`
- [x] Run the fields test: `uv run pytest tests/test_module2.py::test_passages_are_best_first_with_all_their_fields -v`

---

## Step 3: Implement `found_rule_ids()` in `handbook_search.py`
- [x] Implement the function:
  - Build a set of found rule IDs: `found_set = {p["rule_id"] for p in passages}`
  - Use `RULE_ID.findall(reply)` to get all rule IDs mentioned in the reply
  - Filter to keep only IDs that are in `found_set`, preserving order
  - Use a seen set to track already-added IDs (avoid duplicates)
  - Return the filtered list
- [x] Run the filter test: `uv run pytest tests/test_module2.py::test_only_rule_ids_the_search_found_are_kept -v`
- [x] Run the handler integration test: `uv run pytest tests/test_module2.py::test_a_made_up_rule_is_never_shown_as_a_source -v`

---

## Step 4: Run all unit tests
- [x] Run the full test suite: `uv run pytest tests/test_module2.py -v`
- [x] Verify all 6 tests pass (live test skipped)

---

## Step 5: Build the index
- [x] Run `uv run build_index.py`
- [x] Verify it ends with "Rules indexed: 12"

---

## Step 6: Test integration via CLI
- [x] Run `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify the response cites FIN-001 and citations list only rules the reply mentions
- [x] Run `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [x] Verify FIN-099 does not appear in citations

---

## Step 7: Run code quality checks
- [x] Run `uv run check.py`
- [x] Verify all checks pass (Ruff and Pyright)

---

## Step 8: Write test report
- [x] Document the test results with actual output
- [x] Quote the pytest summary line
- [x] Quote the "Rules indexed" line from build_index.py
- [x] Quote relevant parts of ask.py output showing citations
- [x] Quote the check.py results

---

## Notes

- Each step includes verification before moving to the next
- The order matters: split_into_rules() must work before building the index; search() must work before testing found_rule_ids() with real passages
- If a test fails, debug and fix before proceeding
- Keep the implementations simple and focused on the requirements
