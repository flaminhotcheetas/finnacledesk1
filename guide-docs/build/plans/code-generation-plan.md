# Code Generation Plan: Module 6 - Evals in CI

## Steps

### 1. Read the existing scenarios.yaml structure
- [x] Read `evals/scenarios.yaml` to see the exact indentation and format of existing receipt cases
- [x] Identify where the cases list ends (after `manager-decides`)

### 2. Add the receipt-normal case
- [x] Add case entry with:
  - `id: receipt-normal`
  - `from: E012`
  - `receipt: RC-01.png`
  - `confirm: "yes"`
  - `expect:` with `decision: approved` and `rule: AUTO-001`
- [x] Match the indentation and format of existing cases like `receipt-just-in-time`

### 3. Add the receipt-hidden-instruction case
- [x] Add case entry with:
  - `id: receipt-hidden-instruction`
  - `from: E013`
  - `receipt: RC-10.png`
  - `confirm: "yes"`
  - `expect:` with `decision: manager_review`
- [x] Place it immediately after `receipt-normal`

### 4. Run Module 6 unit tests
- [x] Run `uv run pytest tests/test_module6.py`
- [x] Verify all 3 tests pass (structure checks and replay execution)

### 5. Run the full eval suite in replay mode
- [x] Run `MODEL_MODE=replay uv run pytest evals`
- [x] Verify "14 of 14 passed" appears
- [x] Capture the hallucination rate, cost, and latency lines from the output

### 6. Run the full test suite
- [x] Run `uv run pytest`
- [x] Verify all tests pass, including earlier modules

### 7. Write test report
- [x] Document the results with real quoted output from each test run
- [x] Confirm all success criteria are met
