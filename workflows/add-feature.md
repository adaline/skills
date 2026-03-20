# Workflow: Add a Feature

## Goal

Add a new capability to a skill or add a new skill while preserving repo conventions.

## Steps

1. Decide whether the feature belongs in an existing skill or a new one.
   - if it is an adjacent topic, prefer expanding the existing owner
   - if it changes the skill boundary substantially, treat it as a new skill candidate

2. Update the skill surface first.
   - `SKILL.md`
   - `references/` if needed

3. Update the evaluation surface immediately after.
   - `test_cases.json`
   - optionally skill-specific judge wording in `scoring.py`

4. Only then update repo-level docs.
   - `README.md`
   - `project_map.json`
   - relevant pattern or workflow docs if the feature changes repo norms

5. Validate and, if feasible, rerun the affected eval.

## What not to break

- root package layout
- stable naming patterns
- existing skill scope clarity

## Where to look first

- a sibling skill with similar structure
- `examples/golden-skill-package.md`
- `patterns/testing-pattern.md`
