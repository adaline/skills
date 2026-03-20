# Claude Instructions For This Repo

You are working in a public skill-pack repository.

## Default Behavior

- Read the matching root skill and eval directory before editing.
- Prefer the smallest possible change.
- Preserve the repo’s file-based contracts.
- Treat `SKILL.md` as the product and `evals/` as the proof.

## How to Approach Tasks

1. Find the owning skill or eval directory.
2. Read `test_cases.json` before changing skill behavior.
3. Change source files, not generated artifacts.
4. Validate Python syntax after Python edits.

## Patterns To Follow

- Kebab-case skill directories
- One eval directory per skill
- Thin `run_all.py` orchestration
- Fail-fast setup validation in Python
- Rule-based + LLM-as-judge scoring

## What To Avoid

- Do not use unrelated untracked directories in the workspace as repo context.
- Do not manually edit `results.json`.
- Do not refactor all eval scripts into a shared framework unless explicitly asked.
- Do not broaden a skill’s scope without checking overlap with sibling skills.

## Fast Navigation

- Start at [AI.md](/Users/ankit/Desktop/Adaline/AI.md)
- Then read [project_map.json](/Users/ankit/Desktop/Adaline/project_map.json)
- Then inspect the specific root skill and matching `evals/<skill>/`
