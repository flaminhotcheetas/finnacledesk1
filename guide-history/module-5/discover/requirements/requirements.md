# Module 5: Requirements

## Goal
Implement four security functions in `links.py` that protect manager approval links from forgery and ensure each claim is decided exactly once, even under concurrent clicks.

## Functional Requirements

### FR1: HMAC-SHA256 Signature Generation
`sign(payload, key)` creates a cryptographic signature of the payload using HMAC-SHA256.
- **Input:** A string payload and a bytes key
- **Output:** 64 lowercase hexadecimal characters representing the signature
- **How:** Use Python's `hmac.new()` with SHA256 hash, encode the payload as UTF-8
- **Test:** `test_the_signature_is_hmac_sha256_in_hex()` verifies the signature matches the expected HMAC output and is 64 hex characters

### FR2: Signed Token Construction
`make_token(claim_id, decision, expires_at, key)` builds a complete token with its signature.
- **Input:** Claim ID (e.g., "EXP-0035"), decision ("approve" or "reject"), expiry timestamp (int), key (bytes)
- **Output:** A string in the format `claim_id.decision.expires_at.signature`
- **How:** Join the first three parts with dots, sign that string, append the signature
- **Test:** `test_a_good_link_works()` verifies the token has the correct structure and validates successfully

### FR3: Token Validation with Three Checks
`check_token(token, key, now)` validates a token and returns `(outcome, claim_id, decision)`.

**Check 1 - Format validation:** The token must have exactly four parts separated by dots:
- Claim ID matches pattern `EXP-\d+` (e.g., "EXP-0035")
- Decision is exactly "approve" or "reject" (lowercase only)
- Expiry is 1-12 digits
- Signature is exactly 64 hexadecimal characters (0-9, a-f)

**Check 2 - Signature verification:** Reconstruct the payload (first three parts joined by dots), compute its HMAC-SHA256 signature with the key, compare to the token's signature using `hmac.compare_digest()`. Reject if they don't match.

**Check 3 - Expiry check:** Convert the expiry to int and compare to `now`. If `now >= expires_at`, the token has expired.

- **Output:**
  - `("ok", claim_id, decision)` if all three checks pass
  - `("invalid", "", "")` if format or signature check fails
  - `("expired", claim_id, decision)` if the token is expired
- **Tests:**
  - `test_a_changed_letter_is_refused()` - Any altered character fails signature check
  - `test_a_link_signed_with_another_key_is_refused()` - Wrong key produces wrong signature
  - `test_a_badly_formed_token_is_refused()` - Format validation catches malformed tokens
  - `test_an_expired_link_is_refused()` - Expiry check rejects old tokens

### FR4: Atomic "First Click Wins" Decision Recording
`record_decision(conn, claim_id, new_status)` records the manager's decision only if the claim is still waiting.
- **Input:** SQLite connection, claim ID, new status ("approved" or "rejected")
- **Output:** True if this was the first click (decision recorded), False if already decided
- **How:** Execute one UPDATE with a guarded WHERE clause: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`. Check the cursor's rowcount: 1 means first click, 0 means already decided.
- **Why atomic:** Two simultaneous clicks both execute the UPDATE, but only one finds `status = 'manager_review'` still true. The database's row locking ensures they don't both succeed. No commit is performed; the caller manages the transaction.
- **Tests:**
  - `test_the_first_click_records_the_decision()` - First click returns True and updates status
  - `test_a_second_click_changes_nothing()` - Second click returns False, status unchanged
  - `test_a_claim_that_is_not_waiting_is_never_changed()` - Claims not in manager_review state are untouched

## Guardrails

### G1: Signature Timing Attacks are Prevented
**What must never happen:** An attacker learns how much of a forged signature is correct by measuring how long validation takes.

**How code enforces it:** `check_token()` compares signatures using `hmac.compare_digest()`, never `==`. This function takes constant time regardless of where the difference is, preventing timing analysis. Required by the rules and tested implicitly (using `==` would work but be insecure).

### G2: Race Conditions Cannot Double-Decide
**What must never happen:** Two simultaneous clicks both record their decision, or one overwrites the other.

**How code enforces it:** `record_decision()` uses a single guarded UPDATE that checks and sets the status atomically. The WHERE clause includes `status = 'manager_review'`, so at most one UPDATE can match. The row count tells us if we were first. No separate read-then-write that could have a race window. Required by the rules and tested in `test_a_second_click_changes_nothing()`.

### G3: Tokens Cannot Be Forged or Tampered
**What must never happen:** Someone creates a valid token without the secret key, or modifies a token (changing the decision, claim ID, or expiry) without breaking the signature.

**How code enforces it:** The signature is HMAC-SHA256 over the payload. Any change to the payload produces a completely different signature. Only someone with the secret key can generate a valid signature. `check_token()` validates format first (defense in depth), then verifies the signature. Tested in `test_a_changed_letter_is_refused()` and `test_a_link_signed_with_another_key_is_refused()`.

### G4: The Secret Key Never Leaks
**What must never happen:** The signing key appears in logs, error messages, test output, or committed code.

**How code enforces it:** `links.py` has no print or logging statements. It receives the key as a parameter and uses it only for HMAC computation. The key file `data/approval.key` is already in `.gitignore`. Verified at Finish stage with key check command.

## How Requirements Are Tested

| Requirement | Test Method | Pass Criteria |
|-------------|-------------|---------------|
| FR1 (sign) | `test_the_signature_is_hmac_sha256_in_hex()` | Signature matches expected HMAC-SHA256 hex output |
| FR2 (make_token) | `test_a_good_link_works()` | Token structure is correct and validates |
| FR3 (check_token format) | `test_a_badly_formed_token_is_refused()` | Invalid formats return `("invalid", "", "")` |
| FR3 (signature check) | `test_a_changed_letter_is_refused()`, `test_a_link_signed_with_another_key_is_refused()` | Modified tokens and wrong keys return invalid |
| FR3 (expiry check) | `test_an_expired_link_is_refused()` | Expired tokens return `("expired", claim_id, decision)` |
| FR4 (first click) | `test_the_first_click_records_the_decision()` | Returns True, status updated |
| FR4 (second click) | `test_a_second_click_changes_nothing()` | Returns False, status unchanged |
| FR4 (wrong state) | `test_a_claim_that_is_not_waiting_is_never_changed()` | Claims not in manager_review remain unchanged |
| G1 (timing-safe) | Code review | Uses `hmac.compare_digest()` |
| G2 (no race) | Code review + `test_a_second_click_changes_nothing()` | Single guarded UPDATE, no read-then-write |
| G3 (no forgery) | Signature tests | Any tampering breaks signature |
| G4 (no key leak) | `uv run check.py`, key check at Finish | Key never in staged files |

All tests run with `uv run pytest tests/test_module5.py` and full suite with `uv run pytest`. Integration tests use `uv run approvals.py list` and `uv run approvals.py decide "<link>"`.
