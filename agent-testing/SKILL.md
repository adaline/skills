---
name: agent-testing
description: >-
  Design, write, and debug tests for LLM-powered agents — multi-step workflow
  validation, tool call correctness, state management, expected vs actual
  comparison, deterministic and non-deterministic testing. Use when testing
  agent workflows, validating tool calls, checking step-by-step execution,
  writing test scenarios for agents, debugging agent loops, or when the user
  says "test my agent", "validate tool calls", "agent keeps looping",
  "wrong tool selected", "test multi-step workflow", "agent test scenario",
  "expected vs actual", "assert agent output", "mock tool responses",
  "agent regression test", "step-by-step validation", or "agent integration
  test". Does NOT cover prompt engineering (general), model evaluation rubrics,
  observability/tracing, safety guardrails, or deployment pipelines.
---

# Agent Testing

## How to Respond (Follow This)

When helping with agent testing, ALWAYS:
1. Ask what agent type is being tested (single-turn, multi-step, tool-using, conversational).
2. Recommend test scenarios with explicit expected outcomes — not just "run and see."
3. Provide copy-paste test scenario templates with input, expected tool calls, expected output.
4. Include deterministic assertions: assert exact tool name, assert expected argument values, check state.
5. Always mock external tools with fixtures — even for simple tool selection tests, mock the tool so tests are fast and deterministic.
6. For non-deterministic outputs, use semantic assertions: key facts present, format correct, constraints met.

When answering diagnostic questions ("why does my agent loop?", "how do I test tool selection?"):
- Give the concrete test pattern FIRST (exact assertion or mock setup).
- Explain what failure mode it catches.
- End with a copy-paste test scenario or fixture.

---

## Instant Fixes

- `Assert the exact tool name and required arguments for each expected tool call.`
- `Set max_steps limit on agent loops — fail the test if exceeded.`
- `Mock all external tools in tests — never call real APIs in agent test suites.`
- `Compare expected vs actual tool call sequence — order matters for multi-step agents.`
- `Log every agent step: thought → tool_call → tool_result → next_thought for debugging.`
- `Test the "happy path" AND at least 2 edge cases (empty input, tool error, ambiguous request).`
- `Pin model temperature to 0 in tests for maximum reproducibility.`

---

## Decision Engine

| IF you need to test... | THEN use... |
|---|---|
| Tool selection correctness | Assert expected tool name for given input. Test with ambiguous inputs. |
| Tool argument validation | Assert exact argument values or argument schema match |
| Multi-step workflow | Assert tool call sequence (ordered list of expected tool names) |
| Agent termination | Assert agent stops within max_steps. Test with inputs that could cause loops. |
| Error handling | Mock tool returning error. Assert agent handles it: retry, fallback, or inform user. |
| State management | Assert intermediate state after each step. Check state transitions. |
| Non-deterministic output | Semantic assertions: check for key facts, format, and constraint satisfaction |
| Regression testing | Snapshot expected outputs. Compare against baseline with tolerance threshold. |
| Conversation flow | Multi-turn test with assertion at each turn. Check context retention. |

---

## Templates

### Template 1: Tool Call Assertion Test

```python
def test_agent_tool_selection():
    """Assert the agent selects the correct tool with correct arguments."""
    input_query = "What's the weather in San Francisco?"
    result = agent.run(input_query, max_steps=5)

    assert len(result.tool_calls) >= 1, "Agent should make at least one tool call"
    first_call = result.tool_calls[0]
    assert first_call.name == "get_weather", f"Expected get_weather, got {first_call.name}"
    assert first_call.args["location"] == "San Francisco", \
        f"Expected location='San Francisco', got {first_call.args.get('location')}"
```

### Template 2: Multi-Step Workflow Test

```python
def test_multi_step_workflow():
    """Assert correct tool call sequence for a multi-step task."""
    input_query = "Find the cheapest flight from NYC to London and book it"

    expected_sequence = ["search_flights", "compare_prices", "book_flight"]
    result = agent.run(input_query, max_steps=10)

    actual_sequence = [tc.name for tc in result.tool_calls]
    assert actual_sequence == expected_sequence, \
        f"Expected {expected_sequence}, got {actual_sequence}"

    assert result.final_output is not None, "Agent should produce final output"
    assert "confirmation" in result.final_output.lower(), \
        "Final output should contain booking confirmation"
```

### Template 3: Tool Mock & Error Handling

```python
def test_tool_error_handling():
    """Assert agent handles tool errors gracefully."""
    def mock_search(query):
        raise ConnectionError("Service unavailable")

    agent.tools["search"] = mock_search
    result = agent.run("Search for Python tutorials", max_steps=5)

    assert result.status != "error", "Agent should not crash on tool error"
    assert any("unavailable" in step.lower() or "try again" in step.lower()
               for step in result.messages), \
        "Agent should acknowledge the tool failure to the user"
```

### Template 4: Agent Loop Detection Test

```python
def test_no_infinite_loop():
    """Assert agent terminates within max_steps."""
    MAX_STEPS = 10
    input_query = "Keep searching until you find the perfect answer"
    result = agent.run(input_query, max_steps=MAX_STEPS)

    assert result.steps_taken <= MAX_STEPS, \
        f"Agent exceeded max_steps: {result.steps_taken} > {MAX_STEPS}"
    assert result.status == "completed", \
        f"Agent should complete, not {result.status}"
```

### Template 5: Expected vs Actual Comparison

```json
{
  "test_name": "booking_agent_happy_path",
  "input": "Book a table for 2 at an Italian restaurant tonight",
  "expected": {
    "tool_calls": [
      {"name": "search_restaurants", "args": {"cuisine": "Italian"}},
      {"name": "check_availability", "args": {"party_size": 2}},
      {"name": "make_reservation"}
    ],
    "output_contains": ["reservation", "confirmed", "tonight"],
    "max_steps": 8,
    "status": "completed"
  }
}
```

---

### Template 6: Conversation Flow Test (Multi-Turn)

```python
def test_multi_turn_conversation():
    """Assert agent retains context and state across multiple turns."""
    conversation = [
        {"user": "I need help troubleshooting my printer", "turn": 1},
        {"user": "It's an HP LaserJet, model 4050", "turn": 2},
        {"user": "The error light is blinking red", "turn": 3},
    ]
    for msg in conversation:
        result = agent.send(msg["user"])
        assert result.context.get("topic") == "printer_troubleshooting", \
            f"Turn {msg['turn']}: agent lost context, topic={result.context.get('topic')}"

    assert "HP LaserJet" in result.memory or "4050" in result.memory, \
        "Agent should retain device details across turns"
```

### Template 7: Performance & Efficiency Test

```python
import time

def test_agent_response_time():
    """Assert agent responds within latency threshold."""
    TIMEOUT_MS = 5000
    start = time.monotonic()
    result = agent.run("What's the weather?", max_steps=5)
    elapsed_ms = (time.monotonic() - start) * 1000

    assert elapsed_ms < TIMEOUT_MS, \
        f"Agent too slow: {elapsed_ms:.0f}ms > {TIMEOUT_MS}ms threshold"
    assert result.steps_taken <= 3, \
        f"Agent used {result.steps_taken} steps for a simple query (benchmark: ≤3)"
```

---

## Test Scenario Design

### Coverage Matrix

| Category | What to Test | Min Tests |
|----------|-------------|-----------|
| Happy path | Correct tool selection + correct output | 3-5 |
| Edge cases | Empty input, ambiguous query, unsupported request | 2-3 |
| Error handling | Tool failure, timeout, invalid response | 2-3 |
| Loop prevention | Inputs that could cause infinite loops | 1-2 |
| State management | Multi-step with state dependencies | 2-3 |
| Regression | Known-good outputs as snapshots | 5-10 |

### Writing Good Assertions

**Deterministic** (preferred when possible):
- Exact tool name match
- Exact argument value match
- Tool call sequence match
- Step count within bounds

**Semantic** (for non-deterministic outputs):
- Key facts present in output (contains "confirmation", "price")
- Output format correct (JSON parseable, has required fields)
- Constraints satisfied (length < 200 words, no PII)
- Negative assertions (does NOT contain hallucinated data)

---

## Debugging Playbook

| Symptom | Root Cause | Fix |
|---------|------------|-----|
| Agent selects wrong tool | Ambiguous tool descriptions or overlapping names | Make tool descriptions more specific. Test with ambiguous inputs. |
| Agent loops indefinitely | No termination condition or circular reasoning | Set max_steps. Add "if you've already tried X, stop and summarize." |
| Tool arguments are wrong | Agent misreads schema or user input | Assert argument values explicitly. Add argument schema validation. |
| Agent skips steps | Step dependency not clear in prompt | Make step ordering explicit. Test with expected sequence assertion. |
| Different results each run | Temperature > 0 or non-deterministic tools | Set temperature to 0 in tests. Mock all external dependencies. |
| Agent crashes on tool error | No error handling in tool chain | Mock tool errors. Assert graceful degradation instead of crash. |
| Test passes but output is wrong | Assertions too weak | Add semantic assertions: check key facts, format, constraints. |

### Debugging Workflow

1. **Reproduce**: Run the failing test with full step logging enabled.
2. **Trace**: Print each step: thought → tool_call → tool_result → next_thought.
3. **Isolate**: Find the first step where actual differs from expected.
4. **Root cause**: Is it tool selection, argument, or reasoning that went wrong?
5. **Fix**: Adjust agent prompt, tool descriptions, or test expectations.
6. **Regression**: Add the failing case to your test suite permanently.

---

## Anti-Patterns

### NEVER: Test agents by running them and "eyeballing" the output
Manual verification doesn't scale and misses regressions.
FIX: Write explicit assertions for every test case. Automate the test suite.

### NEVER: Call real external APIs in agent tests
Tests become slow, flaky, and expensive. External services change without notice.
FIX: Mock all external tools. Use recorded responses (fixtures) for realistic mocks.

### NEVER: Test only the happy path
Agents fail in creative ways on edge cases.
FIX: Include edge cases (empty input, ambiguous query), error cases (tool failure), and loop cases.

### NEVER: Assert only the final output
The final output can be correct by accident while the intermediate steps are wrong.
FIX: Assert tool call sequence, intermediate state, AND final output.

### NEVER: Use temperature > 0 in test suites
Non-determinism makes tests flaky and failures impossible to reproduce.
FIX: Set temperature to 0 for all agent tests — reproducible results require deterministic settings. Test temperature-sensitivity separately.

---

## Agent Test Checklist

- [ ] **Happy path** tests cover core agent workflows (≥3 scenarios)
- [ ] **Tool call assertions** check tool name, arguments, and sequence
- [ ] **Error handling** tested with mocked tool failures
- [ ] **Loop prevention** tested with max_steps assertion
- [ ] **Edge cases** include empty input, ambiguous query, unsupported request
- [ ] **Mocks** used for all external tools and APIs
- [ ] **Temperature** set to 0 for deterministic test runs
- [ ] **Step logging** enabled for test debugging
- [ ] **Regression suite** captures known-good outputs as snapshots

---

## Extended Resources

- **Advanced patterns** (property-based testing, contract testing, chaos engineering for agents): see [references/patterns.md](references/patterns.md)
- **Review checklist (full rubric with scoring)**: see [references/review-checklist.md](references/review-checklist.md)
