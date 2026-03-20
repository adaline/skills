# Service Pattern

There is no traditional service layer in this repo. The closest equivalent is:

- skill authoring logic in `SKILL.md`
- orchestration logic in `evals/<skill>/run_all.py`
- execution logic in `runner.py`, `scoring.py`, and `report.py`

## Rules

- Keep orchestration thin.
- Keep each eval stage single-purpose:
  - `runner.py`: generate outputs
  - `scoring.py`: compute metrics
  - `report.py`: summarize
- Keep skill guidance operational and copy-paste ready.

## Do

- Put user-facing behavior in the skill file.
- Put generated-artifact logic in the eval pipeline.
- Use `run_all.py` as the only orchestrator for a full local run.

## Don't

- Mix scoring logic into the runner.
- Mix report generation into scoring.
- Turn `SKILL.md` into a theory document without executable advice.

## Real Example From Repo

From [evals/prompt-engineering/run_all.py](/Users/ankit/Desktop/Adaline/evals/prompt-engineering/run_all.py):

```python
for script in ["runner.py", "scoring.py", "report.py"]:
    p = EVALS_DIR / script
    code = subprocess.run([sys.executable, str(p)], cwd=EVALS_DIR)
```

This is the orchestration layer: small, sequential, artifact-driven.

## Correct Way To Implement

If you add a new eval stage, do it only if it has a distinct artifact boundary.

Bad:
- runner computes outputs and scores in one pass

Good:
- runner writes outputs
- scorer reads outputs and writes scores
- reporter reads scores and prints analysis

## Copy-Paste Template

```python
#!/usr/bin/env python3
import subprocess
import sys
from pathlib import Path

EVALS_DIR = Path(__file__).resolve().parent

def main():
    for script in ["runner.py", "scoring.py", "report.py"]:
        code = subprocess.run([sys.executable, str(EVALS_DIR / script)], cwd=EVALS_DIR)
        if code.returncode != 0:
            sys.exit(code.returncode)

if __name__ == "__main__":
    main()
```
