# Workflow: Fix a Bug

## Goal

Fix a concrete defect in a skill or eval harness without broad refactoring.

## Steps

1. Identify the affected module.
   - skill behavior issue: inspect `<skill>/SKILL.md`
   - scoring issue: inspect `evals/<skill>/scoring.py`
   - execution issue: inspect `evals/<skill>/runner.py` or `run_all.py`

2. Confirm the contract around it.
   - root skill directory name
   - matching eval directory
   - expected artifacts (`results.json`, `scores.json`)

3. Read the matching `test_cases.json`.
   - this is the fastest way to understand intended behavior

4. Make the smallest possible change.
   - preserve baseline-vs-treatment comparisons
   - preserve path contracts

5. Validate.
   - `python3 -m compileall evals`
   - rerun the affected `evals/<skill>/run_all.py` if the bug touches execution or scoring

## What not to break

- skill/eval name alignment
- report stage ordering
- benchmark credibility

## Where to look first

- [AI.md](/Users/ankit/Desktop/Adaline/AI.md)
- the affected root `SKILL.md`
- the affected `evals/<skill>/test_cases.json`
