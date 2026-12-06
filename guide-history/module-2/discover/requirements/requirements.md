# Module 2: Requirements - RAG over the Handbook

## Goal

Enable FinnacleDesk to answer Finance questions using the company handbook instead of Gemini's general knowledge. The desk searches the handbook for relevant rules, gives them to Gemini as context, and shows only the rules that the search actually found as sources. This ensures the Finance team can verify every answer against the handbook.

## Functional Requirements

### FR1: Split the handbook into searchable passages
**Requirement:** The handbook is split into 12 passages, one per rule, each identified by its rule ID (e.g., FIN-001, AUTO-001).

**How it works:** `split_into_rules()` uses the given `RULE_ID_PATTERN` regex to find each rule heading (e.g., "### **FIN-001 Meals**"). It extracts:
- `rule_id`: the ID from the heading (e.g., "FIN-001")
- `title`: the title from the heading (e.g., "Meals")
- `text`: the rule's content, from the end of its heading to the start of the next level-3 heading (###), trimmed
- `full_content`: what gets embedded, formatted as "{rule_id} {title}\n\n{text}"

**Test:** `test_the_handbook_splits_into_its_12_rules()` confirms 12 rules are extracted with valid IDs. `test_each_rule_has_its_id_title_and_text()` checks FIN-001 contains "2,500" and doesn't swallow FIN-003's text.

### FR2: Find the closest handbook passages by meaning
**Requirement:** Given a question, return the 5 (TOP_K) most relevant handbook passages, sorted best match first, each with a similarity score from 0 to 1.

**How it works:** `search()` calls `embed_question()` to convert the question to a vector, then queries the ChromaDB collection using cosine similarity. For each result, the score is calculated as `max(0, min(1, 1 - distance))` where distance is the cosine distance Chroma returns. This ensures the score stays in [0, 1], where 1 means identical vectors (perfect match) and 0 means opposite vectors (no match).

**Test:** `test_the_closest_rule_comes_first()` and `test_passages_are_best_first_with_all_their_fields()` use a fake index and embedder to verify that FIN-003 (the closest match) comes first, scores are descending, and each passage includes rule_id, title, text, source, and score.

### FR3: Show only rules the search found as sources
**Requirement:** The desk cites only rule IDs that (a) the reply mentions AND (b) the search actually found. A hallucinated rule ID like FIN-099 is never shown as a source.

**How it works:** `found_rule_ids()` scans the reply with the regex `\b[A-Z]+-\d{3}\b` (word boundaries) to find mentioned rule IDs, keeps only those present in the search's passages, and returns them in the order the reply first names them. No AI call is involved—it's plain Python string matching.

**Test:** `test_only_rule_ids_the_search_found_are_kept()` checks that FIN-099 is filtered out when only FIN-001 and FIN-003 were found. `test_a_made_up_rule_is_never_shown_as_a_source()` confirms that when Gemini's reply mentions both FIN-001 (found) and FIN-099 (not found), only FIN-001 appears in the citations list.

## Guardrails

### G1: No hallucinated sources
**What must never happen:** A rule ID that the search didn't find must never appear in the citations list.

**How code enforces it:** `found_rule_ids()` acts as a filter: it only returns IDs present in the `passages` list. Even if Gemini names FIN-099, the function drops it if the search didn't find it.

**Test:** `test_a_made_up_rule_is_never_shown_as_a_source()` explicitly checks this: the reply cites FIN-099, but the search only found FIN-001 and FIN-011, so only those two can appear in the response.

### G2: Rule text boundaries are correct
**What must never happen:** A rule's text must not swallow the next rule's heading or content.

**How code enforces it:** `split_into_rules()` finds the next level-3 heading (###) that matches `RULE_ID_PATTERN` and stops the current rule's text just before it. This ensures each rule gets exactly its own content.

**Test:** `test_each_rule_has_its_id_title_and_text()` verifies that FIN-001's text contains "2,500" (its own content) but not "FIN-003" (the next rule).

### G3: Scores are always between 0 and 1
**What must never happen:** A similarity score outside [0, 1] would confuse the confidence calculation in handler.py.

**How code enforces it:** The score calculation clamps the result: `max(0, min(1, 1 - distance))`. Even if numerical precision causes a tiny overshoot, the score stays in bounds.

**Test:** `test_passages_are_best_first_with_all_their_fields()` asserts `all(0.0 <= s <= 1.0 for s in scores)`.

## Out of Scope

- Changing the embedding model, download logic, or ChromaDB settings (all given).
- Modifying `handler.py`, `main.py`, the UI, or the locked test file.
- Adding new rule formats or handling malformed handbook structure.
- Improving search beyond cosine similarity (e.g., re-ranking, hybrid search).
