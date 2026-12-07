# Requirements verification questions: Module 4

## Question 1: Duplicate detection - Vendor normalization details
When normalizing vendor names for duplicate detection (ignoring capitals and extra spaces), should we also:
- **A) Only normalize capitals and collapse multiple spaces** ✓ (Recommended)
- B) Also strip leading/trailing spaces
- C) Also remove punctuation like commas or periods
- D) Other (please describe)

**Why A:** The docstring says "ignoring capitals and extra spaces", and the test shows `"Cafe  Aroma "` matching `"CAFE AROMA"`. Stripping leading/trailing spaces is a natural part of normalizing "extra spaces", but going further risks false positives (e.g., "Cafe-Aroma" vs "Cafe Aroma").

[Answer]:A

## Question 2: Date comparison for FIN-003
The docstring says "30 days passes, 31 fails". Should we:
- **A) Calculate age as (today - expense_date).days and check if <= 30** ✓ (Recommended)
- B) Use a different calculation method
- C) Include boundary checks for future dates
- D) Other (please describe)

**Why A:** The test shows expense_date "2026-11-09" (exactly 30 days before TODAY "2026-12-09") passes, and "2026-11-08" (31 days) fails. Direct subtraction with `.days` gives the exact number of calendar days.

[Answer]:A

## Question 3: Order of refusal reasons
When a claim fails multiple rules (e.g., both duplicate and over deadline), the docstring says duplicates win over deadline. Should we:
- **A) Check all three rules but return the first failure in this priority: FIN-008, then FIN-003, then FIN-001** ✓ (Recommended)
- B) Stop checking after the first failure
- C) Check all rules and report all failures
- D) Other (please describe)

**Why A:** The test `test_a_duplicate_wins_over_the_deadline` explicitly checks that a claim that is both duplicate and late is refused with decided_by "FIN-008". This means we must check all rules but prioritize the refusal reason. The docstring lists rules "in this order" (FIN-001, FIN-003, FIN-008), which I interpret as checking order, but refusal priority is reversed.

[Answer]:A

## Question 4: Empty or missing grade
When an employee has no grade (empty string ""), should we:
- **A) Treat it as "no limit known" and send to manager_review** ✓ (Recommended)
- B) Use a default grade
- C) Treat as a failed check
- D) Other (please describe)

**Why A:** The test `test_no_known_limit_for_the_grade_goes_to_the_manager` confirms that grade="" should go to manager_review. The docstring says "anything not clearly fine goes to a person, never to approval."

[Answer]:A

## Question 5: Check descriptions ("checked" field)
Each check must include what was compared. Should the format be:
- **A) Human-readable descriptions with the actual values compared** ✓ (Recommended)
- B) Structured data (e.g., JSON)
- C) Brief codes
- D) Other (please describe)

**Why A:** The test `test_each_check_says_what_was_compared` only asserts that `check["checked"]` is truthy (not empty) and is useful for debugging. Looking at `claim_decision.py`, the checks there use full sentences like "category read from the receipt: meal". This suggests human-readable format.

[Answer]:A

## Assumptions

1. **Date parsing:** The expense_date arrives as a string in "YYYY-MM-DD" format and needs to be parsed to `datetime.date` for comparison with the `today` parameter.

2. **Amount type:** The claim amount arrives as a number (int or float), and the meal limits in rules are floats. Direct numeric comparison works.

3. **Vendor normalization approach:** I'll use `.strip().replace()` to collapse multiple spaces into one, then `.lower()` for case-insensitive comparison when building the duplicate detection set.

4. **Check structure:** Each check is a dict with four keys: `rule_id`, `name`, `checked`, and `passed` (boolean). All three checks are always added to the result, even if one fails.

5. **Result structure:** The function returns exactly three keys: `decision` (str: "approved", "refused", or "manager_review"), `decided_by` (str: rule ID or empty string), and `checks` (list of dicts).

6. **Manager review conditions:** These send to manager_review with decided_by="": amount over meal limit, grade not in meal_limit dict, or any other unexpected condition.
