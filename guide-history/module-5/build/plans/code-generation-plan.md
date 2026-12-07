# Module 5: Code Generation Plan

## Step 1: Implement sign() - HMAC-SHA256 signature generation
- [x] Import `hmac` and `hashlib` at the top of `links.py`
- [x] Encode the payload string to UTF-8 bytes: `payload.encode('utf-8')`
- [x] Create HMAC object: `hmac.new(key, payload_bytes, hashlib.sha256)`
- [x] Get the hexadecimal digest: `.hexdigest()` returns lowercase hex string
- [x] Return the hex string (automatically 64 characters for SHA256)
- [x] Verify: Check that the test `test_the_signature_is_hmac_sha256_in_hex()` passes

## Step 2: Implement make_token() - Build signed tokens
- [x] Join the first three parts with dots: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Create the payload string from claim_id, decision, and expires_at
- [x] Call `sign(payload, key)` to get the signature
- [x] Return the complete token: `f"{payload}.{signature}"`
- [x] Verify: Check that `test_a_good_link_works()` passes

## Step 3: Implement check_token() - Validate tokens with three checks
- [x] Strip whitespace from the token: `token = (token or "").strip()`
- [x] Split the token by dots: `parts = token.split(".")`
- [x] **Format validation:** Check that there are exactly 4 parts
- [x] Extract the four parts: `claim_id, decision, expiry_str, signature = parts`
- [x] Validate claim_id matches pattern `EXP-\d+` using a regex or manual check
- [x] Validate decision is exactly "approve" or "reject"
- [x] Validate expiry_str is 1-12 digits (all numeric, reasonable length)
- [x] Validate signature is exactly 64 hexadecimal characters (0-9, a-f)
- [x] If any format check fails, return `("invalid", "", "")`
- [x] **Signature verification:** Reconstruct payload from first three parts
- [x] Compute expected signature: `sign(payload, key)`
- [x] Compare using `hmac.compare_digest(expected_signature, signature)`
- [x] If signatures don't match, return `("invalid", "", "")`
- [x] **Expiry check:** Convert expiry_str to int
- [x] Compare: if `now >= expires_at`, return `("expired", claim_id, decision)`
- [x] If all checks pass, return `("ok", claim_id, decision)`
- [x] Verify: Check that all check_token tests pass (changed letter, wrong key, bad form, expired)

## Step 4: Implement record_decision() - Atomic "first click wins"
- [x] Execute the guarded UPDATE with two WHERE conditions:
  - `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
- [x] Parameters: `(new_status, claim_id)`
- [x] Get the cursor from `conn.execute()`
- [x] Check the rowcount: `cursor.rowcount`
- [x] Return `True` if rowcount is 1 (first click, we changed it)
- [x] Return `False` if rowcount is 0 (already decided, nothing changed)
- [x] Do NOT call `conn.commit()` - the caller manages the transaction
- [x] Verify: Check that all record_decision tests pass (first click, second click, wrong state)

## Step 5: Run all Module 5 tests
- [x] Execute: `uv run pytest tests/test_module5.py -v`
- [x] Verify: All 10 tests pass
- [x] Record the summary line from pytest output

## Step 6: Run the full test suite
- [x] Execute: `uv run pytest`
- [x] Verify: All tests from earlier modules still pass
- [x] Record the summary line showing total passed

## Step 7: Run integration tests
- [x] Execute: `uv run approvals.py list`
- [x] Verify: Shows at least one waiting claim with Approve and Reject links
- [x] If no claims waiting, file RC-10 as E013 first (see success criteria)
- [x] Copy one Approve link for the next test

## Step 8: Test decision recording
- [x] Execute: `uv run approvals.py decide "<approve_link>"`
- [x] Verify: Prints "Decision recorded: approved"
- [x] Execute the same command again
- [x] Verify: Prints "Decision already recorded"

## Step 9: Run code quality checks
- [x] Execute: `uv run check.py`
- [x] Verify: All lines pass
- [x] Fix any issues if check.py reports failures

## Step 10: Write test report
- [x] Create a short summary with real output quotes from steps 5-9
- [x] Include: pytest summary lines, approvals.py output, check.py result
- [x] Present to student with checklist verification
