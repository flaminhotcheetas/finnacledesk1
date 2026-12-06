# Module 2: Requirements Verification Questions

## Question 1: Rule text boundaries
When a rule's text includes lists or sub-sections, should its text end at the next level-3 heading (###), or could a rule's text also stop at a level-2 heading (##)?

**A)** Only at the next level-3 heading (###) that matches RULE_ID_PATTERN  
**B)** At the next level-3 heading (###) even if it doesn't match RULE_ID_PATTERN  
**C)** At any heading (## or ###), whichever comes first  
**D)** Other (please describe)

**Recommended:** A - The handbook shows only level-3 headings for rules, with rule IDs like "### **FIN-001 Meals**". A rule's text should run to the next rule heading.

[Answer]:A

---

## Question 2: Score calculation and bounds
ChromaDB returns a cosine distance (0 means identical vectors, 2 means opposite). The score we show is 1 minus this distance. Should we clamp the result to [0, 1], or trust that cosine distance will always be in [0, 2]?

**A)** Clamp the score with max(0, min(1, 1 - distance)) to guarantee [0, 1]  
**B)** Simply return 1 - distance, trusting Chroma's cosine output is always [0, 2]  
**C)** Raise an error if the score falls outside [0, 1]  
**D)** Other (please describe)

**Recommended:** A - Clamping ensures the score is always between 0 and 1, even if numerical precision causes a tiny overshoot.

[Answer]:A

---

## Question 3: Finding cited rule IDs
When extracting rule IDs from the reply, should we look for them anywhere in the text, or only in certain patterns (e.g., "FIN-001" or "per FIN-001" but not inside a URL or file path)?

**A)** Match any occurrence of the pattern [A-Z]+-\d{3}, anywhere in the reply  
**B)** Match only when the ID appears as a standalone word (word boundaries)  
**C)** Match only when the ID is in a sentence (not in code blocks or URLs)  
**D)** Other (please describe)

**Recommended:** B - Using word boundaries (\b[A-Z]+-\d{3}\b) ensures we match rule IDs mentioned in the reply without catching fragments inside other text.

[Answer]:B

---

## Question 4: Order of cited rules
When multiple rules are cited in the reply, should we return them in the order they first appear in the reply, or sort them by their search score?

**A)** The order they first appear in the reply  
**B)** Sorted by search score, best match first  
**C)** Alphabetically by rule ID  
**D)** Other (please describe)

**Recommended:** A - The task says "in the order the reply first names them", which preserves the reply's narrative flow.

[Answer]:A

---

## Question 5: Empty or missing results
If the handbook search returns no passages (index not built, or query fails), should handler.py still call Gemini without handbook context, or return an error message?

**A)** Call Gemini without handbook context (current behavior)  
**B)** Return an error message telling the user to build the index  
**C)** Return a polite message saying the handbook is unavailable  
**D)** Other (please describe)

**Recommended:** A - The code already checks _INDEX_EXISTS and falls back to calling Gemini without the handbook. This is graceful and allows the desk to still answer general questions.

[Answer]:A

---

## Question 6: Rule full_content format
The full_content field for a rule should be what gets embedded. Should it be "{rule_id} {title}\n\n{text}" or a different format?

**A)** "{rule_id} {title}\n\n{text}" as specified in the docstring  
**B)** "{rule_id}: {title}\n{text}" with colon and single newline  
**C)** Just "{text}" without the ID and title  
**D)** Other (please describe)

**Recommended:** A - The docstring explicitly states this format, and including the rule ID and title helps the embedding capture the rule's identity.

[Answer]:A

---

## Assumptions

1. **The handbook structure is stable:** All rules follow the pattern "### **[ID] [Title]**" with ID matching [A-Z]+-\d{3}.

2. **ChromaDB cosine similarity:** The collection uses cosine distance (as set in build_index.py with metadata={"hnsw:space": "cosine"}), so distance 0 is identical and distance 2 is opposite.

3. **TOP_K is sufficient:** Returning 5 passages (TOP_K = 5) gives enough context for Gemini to answer most questions.

4. **No duplicate rule IDs:** Each rule ID appears exactly once in the handbook.

5. **Gemini may hallucinate rule IDs:** The LLM might name rules that don't exist (like FIN-099), so found_rule_ids() must filter them out.

6. **The tests are the contract:** The locked test file defines the exact behavior expected, especially around edge cases.
