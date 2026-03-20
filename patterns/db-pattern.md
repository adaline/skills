# File-Backed Persistence Pattern

This repo does not have a database or repository layer. Persistence is file-based.

That makes the “DB pattern” here a path-and-artifact contract pattern.

## Rules

- Treat JSON files under `evals/` as structured artifacts with stable producers and consumers.
- Source inputs live in version control.
- Generated outputs should be reproducible from source inputs and code.
- Do not hand-edit generated artifacts unless the repo explicitly treats them as curated snapshots.

## Do

- Read `test_cases.json` as the source dataset.
- Write `results.json` as the transient output of a run.
- Write `scores.json` as the scored output of the same run.

## Don't

- Add hidden file formats for one skill only.
- Make one eval directory depend on another skill’s generated artifacts.
- Treat `results.json` as long-lived truth.

## Real Example From Repo

From [evals/llm-evaluation/runner.py](/Users/ankit/Desktop/Adaline/evals/llm-evaluation/runner.py):

```python
TEST_CASES_PATH = EVALS_DIR / "test_cases.json"
RESULTS_PATH = EVALS_DIR / "results.json"
```

From [evals/llm-evaluation/scoring.py](/Users/ankit/Desktop/Adaline/evals/llm-evaluation/scoring.py):

```python
RESULTS_PATH = EVALS_DIR / "results.json"
SCORES_PATH = EVALS_DIR / "scores.json"
```

## Correct Way To Implement

If you add a new persisted artifact:

1. Keep it inside the matching `evals/<skill>/` directory
2. Make one script the clear producer
3. Make downstream consumers explicit
4. Document whether it is source, transient, or benchmark artifact

## Copy-Paste Template

```python
from pathlib import Path

EVALS_DIR = Path(__file__).resolve().parent
INPUT_PATH = EVALS_DIR / "test_cases.json"
OUTPUT_PATH = EVALS_DIR / "results.json"
```
