# Testing Pattern

Testing in this repo is evaluation-driven, not unit-test driven.

Each skill is validated by comparing model outputs with and without the skill injected as a system prompt.

## Rules

- Every skill should have a matching eval directory.
- Every eval directory should have:
  - `test_cases.json`
  - `runner.py`
  - `scoring.py`
  - `report.py`
  - `run_all.py`
- Keep the baseline input identical between without-skill and with-skill runs.
- Judge prompt content should be skill-specific.

## Do

- Use `expected_signals` for rule-based scoring.
- Use LLM-as-judge for secondary quality scoring.
- Keep the report focused on deltas and failure analysis.

## Don't

- Compare different user prompts between baseline and treatment.
- Reuse the same generic judge prompt across all skills without adapting criteria.
- Change test cases without reconsidering benchmark implications.

## Real Example From Repo

From [evals/prompt-engineering/runner.py](/Users/ankit/Desktop/Adaline/evals/prompt-engineering/runner.py):

```python
out_without = run_one(client, user_input, None)
out_with = run_one(client, user_input, skill_text)
```

This is the most important testing invariant in the repo.

## Correct Way To Implement

For a new skill:

1. Create 10+ representative cases
2. Add `expected_signals`
3. Run the same user input twice
4. Score both outputs
5. Report the delta

## Copy-Paste Template

```json
[
  {
    "id": "case_1",
    "category": "happy_path",
    "input": "User task here",
    "expected_signals": ["signal_a", "signal_b", "signal_c"]
  }
]
```
