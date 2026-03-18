# Agent Testing Review Checklist

Score each criterion 0 (missing) or 1 (present). A production agent test suite should score ≥8/10.

---

## 1. Happy Path Coverage (0 or 1)

**Pass**: ≥3 test scenarios covering core agent workflows with explicit expected outcomes.

**Fail**: No happy path tests, or only 1-2 scenarios.

---

## 2. Tool Call Assertions (0 or 1)

**Pass**: Tests assert tool name, arguments, and call sequence for each expected tool invocation.

**Fail**: Tool calls not asserted — only final output checked.

---

## 3. Error Handling Tests (0 or 1)

**Pass**: Tests with mocked tool failures. Agent handles errors gracefully (retry or inform user).

**Fail**: No error handling tests — agent behavior on tool failure unknown.

---

## 4. Loop Prevention (0 or 1)

**Pass**: max_steps limit set and tested. Agent terminates within bounds.

**Fail**: No loop detection — agent could run indefinitely.

---

## 5. Edge Cases (0 or 1)

**Pass**: Tests include empty input, ambiguous query, and unsupported request scenarios.

**Fail**: Only happy path tested — edge cases untested.

---

## 6. External Mocking (0 or 1)

**Pass**: All external tools and APIs mocked. No real network calls in tests.

**Fail**: Tests call real APIs — flaky, slow, and expensive.

---

## 7. Deterministic Setup (0 or 1)

**Pass**: Temperature set to 0. Seeds fixed. Results reproducible across runs.

**Fail**: Non-deterministic tests — failures impossible to reproduce.

---

## 8. Step-Level Logging (0 or 1)

**Pass**: Each agent step (thought → tool call → result) logged for debugging.

**Fail**: Only final output captured — debugging failures requires re-running.

---

## 9. Semantic Assertions (0 or 1)

**Pass**: For non-deterministic outputs, assertions check key facts, format, and constraints.

**Fail**: Only string equality checks — tests break on minor wording changes.

---

## 10. Regression Suite (0 or 1)

**Pass**: Known-good outputs captured as snapshots. New runs compared against baseline.

**Fail**: No regression tracking — regressions go unnoticed.

---

## Scoring Summary

| Score | Assessment | Action |
|-------|-----------|--------|
| 10/10 | Production ready | Ship with confidence |
| 8-9/10 | Strong | Fix gaps before launch |
| 6-7/10 | Risky | Agent may fail silently in production |
| ≤5/10 | Dangerous | Test suite provides false confidence |
