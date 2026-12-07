# Module 5: Requirements Questions

## Question 1: Token validation - what happens when parts are missing?
If a token has fewer than 4 parts (e.g., "EXP-0035.approve.1795755245" without the signature), should we:

A. Return `("invalid", "", "")` immediately ✓ **Recommended**
B. Try to validate it anyway with an empty signature
C. Raise an exception
D. Other (please describe)

**Why A:** The docstring says "wrong form" is invalid. A token without all four parts separated by dots doesn't match the required form `claim_id.decision.expires_at.signature`.

[Answer]:A

## Question 2: Claim ID format validation
The docstring says "claim IDs look like EXP-0035". Should check_token reject tokens where:

A. The claim ID doesn't match the pattern `EXP-\d+` (e.g., "ABC-123" or "EXP-X") ✓ **Recommended**
B. Any claim ID format is acceptable as long as it's not empty
C. The claim ID must exist in the database
D. Other (please describe)

**Why A:** The docstring explicitly states "claim IDs look like EXP-0035", and the test file's TOKEN_PATTERN enforces `EXP-\d+`. This provides defense in depth: even if someone gets the signature right for a malformed ID, we reject it.

[Answer]:A

## Question 3: Expiry timestamp validation
For the expiry field (the third part), should we reject tokens where:

A. The expiry contains non-digits or is longer than 12 digits ✓ **Recommended**
B. Any numeric string is acceptable
C. The expiry must be a reasonable future date (not year 3000)
D. Other (please describe)

**Why A:** The docstring says "the expiry is digits" and the signature must be "64 hex characters". This keeps validation simple and clear. 12 digits covers timestamps through year 2286 (reasonable for expiry validation).

[Answer]:A

## Question 4: Race condition in record_decision
When two clicks arrive simultaneously, the guarded UPDATE ensures only one succeeds. Should record_decision:

A. Return True if rowcount is 1, False if 0 ✓ **Recommended**
B. Return True if rowcount >= 1 (in case of database quirks)
C. Raise an exception if rowcount is not exactly 1
D. Other (please describe)

**Why A:** The WHERE clause (`status = 'manager_review'`) combined with a primary key match means exactly 0 or 1 rows can match. Rowcount 1 means this was the first click (we changed it from manager_review). Rowcount 0 means someone else already decided it.

[Answer]:A

## Question 5: Case sensitivity in decision validation
The token format specifies decision is "approve" or "reject" (lowercase). Should check_token:

A. Accept only lowercase "approve" and "reject" ✓ **Recommended**
B. Accept any case variation ("Approve", "REJECT", etc.)
C. Normalize to lowercase before checking
D. Other (please describe)

**Why A:** The spec is explicit: "the decision is approve or reject" (lowercase). The signature covers the exact string, so "Approve" would have a different signature than "approve". This is defense in depth: even if someone modifies a URL by hand, we reject it on format before checking the signature.

[Answer]:A

## Question 6: Whitespace handling in check_token
If a token has leading/trailing whitespace (from copy-paste or URL handling), should check_token:

A. Strip whitespace before validation, as approvals.py does with token_from_link ✓ **Recommended**
B. Reject any token with whitespace as invalid
C. Leave whitespace handling to the caller
D. Other (please describe)

**Why A:** approvals.py already strips with `(token or "").strip()` before calling us, but doing it in check_token too makes the function more robust and easier to test. The signature is over the content, not the whitespace.

[Answer]:A

## Assumptions

1. **The secret key is always 32 bytes:** approvals.py generates it with `secrets.token_bytes(32)`, and all signatures assume this length.

2. **Expiry comparison is at-or-after:** A token expires when `now >= expires_at`, meaning the token is invalid at exactly the expiry timestamp (not one second after).

3. **Status values are exact matches:** The WHERE clause checks `status = 'manager_review'` exactly, so the claim must be in this exact state.

4. **No logging in links.py:** The rules say never print or log the key. Since links.py receives the key as a parameter, we do no logging at all to avoid accidental key exposure.

5. **UTF-8 encoding for HMAC:** Python's hmac module requires bytes. We encode the payload string as UTF-8, which is Python's default and handles all claim IDs, decisions, and timestamps correctly.

6. **Lowercase hex output:** The signature must be "64 lower-case hexadecimal characters" per the docstring. Python's `hex()` and `hexdigest()` produce lowercase by default.
