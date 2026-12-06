# Module 2: Execution Plan

## Overview
This module fills three functions in two files. No new files are added, no given code is changed, and all existing tests remain locked.

## Files to Change

### 1. `build_index.py` - `split_into_rules()`
**What changes:** Fill the `split_into_rules()` function (currently raises `NotImplementedError`).

**Why:** This function parses the cleaned handbook text and extracts each rule as a separate passage that can be embedded and stored in ChromaDB.

**How:** 
- Use `RULE_ID_PATTERN.finditer(text)` to find all rule headings (e.g., "### **FIN-001 Meals**")
- For each match, extract `rule_id` (group 1) and `title` (group 2)
- Extract `text` from the end of the heading to the start of the next heading, trimmed
- Build `full_content` as `f"{rule_id} {title}\n\n{text}"`
- Return a list of dicts, each with `rule_id`, `title`, `text`, `full_content`

**Lines affected:** Approximately lines 54-67 (the function body)

---

### 2. `handbook_search.py` - `search()`
**What changes:** Fill the `search()` function (currently raises `NotImplementedError`).

**Why:** This function takes a question, finds the most relevant handbook passages using vector similarity, and returns them with scores.

**How:**
- Call `embed_question(question)` to get the question's vector
- Call `open_collection()` to get the ChromaDB collection
- Query the collection with `collection.query(query_embeddings=[question_vector], n_results=TOP_K)`
- Extract results from the query response (ids, distances, metadatas)
- For each result, build a dict with `rule_id`, `title`, `text`, `source` (from metadata) and `score` = `max(0, min(1, 1 - distance))`
- Return the list of passage dicts, best match first

**Lines affected:** Approximately lines 54-62 (the function body)

---

### 3. `handbook_search.py` - `found_rule_ids()`
**What changes:** Fill the `found_rule_ids()` function (currently raises `NotImplementedError`).

**Why:** This function filters the reply's cited rule IDs to include only those the search actually found, preventing hallucinated sources.

**How:**
- Extract all rule IDs from passages into a set: `{p["rule_id"] for p in passages}`
- Use `RULE_ID.findall(reply)` to find all rule IDs mentioned in the reply (matches `\b[A-Z]+-\d{3}\b`)
- Keep only IDs that appear in both the reply and the found set
- Preserve the order they first appear in the reply (use a list comprehension or loop with seen tracking)
- Return the filtered list

**Lines affected:** Approximately lines 66-72 (the function body)

---

## Tests to Run

### Unit tests
Run `uv run pytest tests/test_module2.py` to verify:
- `test_the_handbook_splits_into_its_12_rules()` - 12 rules extracted with valid IDs
- `test_each_rule_has_its_id_title_and_text()` - FIN-001 has correct title, text, boundaries
- `test_the_closest_rule_comes_first()` - Fake index returns best match first
- `test_passages_are_best_first_with_all_their_fields()` - Scores descending, all fields present
- `test_only_rule_ids_the_search_found_are_kept()` - FIN-099 filtered out
- `test_a_made_up_rule_is_never_shown_as_a_source()` - Handler integration test

The live test (`test_live_the_meal_question_finds_fin_001`) is skipped unless `RUN_LIVE=1`.

### Index building
Run `uv run build_index.py` to verify:
- Downloads or uses saved handbook
- Cleans markdown artifacts
- Splits into 12 rules
- Embeds each rule with Gemini
- Stores in ChromaDB
- Ends with "Rules indexed: 12"

### Integration tests via CLI
Run `uv run ask.py "What is my meal limit?" --as E012` to verify:
- Searches the handbook
- Returns FIN-001 in citations
- Shows only rules the reply actually mentions

Run `uv run ask.py "What does rule FIN-099 say?" --as E012` to verify:
- FIN-099 (non-existent) does not appear in citations

### Code quality
Run `uv run check.py` to verify:
- Ruff linting passes
- Pyright type checking passes

---

## What Will NOT Be Done

1. **No changes to given code:** The download logic, `clean_markdown()`, `embed_passages()`, `build_index()`, `open_collection()`, `embed_question()`, `handler.py`, `main.py`, and the UI remain untouched.

2. **No test file modifications:** `tests/test_module2.py` is locked. Any additional tests go in a new file (not planned for this module).

3. **No dependency changes:** `chromadb` stays at 1.5.9 as pinned in `pyproject.toml`.

4. **No new features:** No re-ranking, hybrid search, or additional search algorithms beyond cosine similarity.

5. **No error handling beyond existing:** The code assumes valid inputs; edge cases like empty handbook or malformed rules are not handled beyond what's already in place.

---

## Estimated Work

**Unit of work 1:** Implement the three functions  
**Unit of work 2:** Test and verify all success criteria

Each unit takes one focused session. Total effort: ~2 hours for a student learning RAG concepts.
