# Requirements Verification Questions: Module 3a

## Q1: Error handling for missing asker
When the tool is called with no asker_id in the request metadata, what should the error message say?

**Options:**
A. "No asker_id in request metadata"
B. "Missing asker information"
C. "Cannot retrieve claims without asker_id"
D. Other (please describe)

**Recommended:** B — Clear and user-friendly without exposing internal implementation details like "metadata".

[Answer]: B

---

## Q2: Empty results for unknown employee
When an employee ID in the metadata is not found in employees.csv (or has no claims), what should the tool return?

**Options:**
A. An empty list `[]`
B. An error saying "Employee not found"
C. An error saying "No claims found"
D. Other (please describe)

**Recommended:** A — The test `test_an_unknown_employee_gets_no_claims` expects an empty list, which is the simplest and most useful behavior.

[Answer]: A

---

## Q3: Date format validation
The expense_date and submitted_on fields are stored in the CSV. Should the tool validate that these are proper dates before returning them?

**Options:**
A. No, return them exactly as they are in the CSV (the test expects "2026-12-07")
B. Yes, parse and re-format them to ensure YYYY-MM-DD
C. Yes, and raise an error if any date is invalid
D. Other (please describe)

**Recommended:** A — The CSV is synthetic and controlled; validation adds complexity without benefit for this learning module.

[Answer]: A

---

## Q4: Logging level
The tool should log when it's called. What should it log?

**Options:**
A. Only the asker_id: `logger.info("get_my_expense_claims called by %s", asker_id)`
B. The asker_id and the number of claims returned
C. Nothing (no logging)
D. Other (please describe)

**Recommended:** A — Matches the pattern in `search_handbook`, provides audit trail without cluttering logs with result sizes.

[Answer]: A

---

## Assumptions

1. **CSV structure is stable**: The expense_claims.csv file has exactly the 9 columns shown in the test (claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on), and each row is valid.

2. **No concurrent writes**: The CSV file is read-only during the desk's operation; no tool writes to it.

3. **Amount is already a number**: The CSV stores amounts as integers (650, 900, etc.), and the tool returns them as-is. The description will clarify they are in rupees.

4. **Sorting by submitted_on**: "Newest first" means sorting by the `submitted_on` field in descending order, as that's when the claim entered the system (the `expense_date` is when the expense happened, which could be earlier).

5. **No pagination**: The tool returns all claims for the employee. If an employee has hundreds of claims, all are returned (the test data has at most 2 claims per employee).

6. **Field names match CSV headers exactly**: The JSON returned will use the same field names as the CSV headers (claim_id, employee_id, etc.) with no transformation.
