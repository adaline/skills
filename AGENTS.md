# AGENTS.md

This repository contains installable agent skills plus an evaluation harness that measures whether each skill improves output quality.

## Working Agreement

- Treat each skill as a product artifact, not a loose note.
- Keep skill scope narrow and opinionated.
- When changing a skill’s behavior materially, update the matching eval inputs or scoring logic in the same change.
- Do not hand-edit generated eval results.

## Repository Map

- `<skill-name>/SKILL.md`: the skill instructions
- `<skill-name>/references/`: supporting patterns and review material
- `evals/<skill-name>/`: evaluation harness for that skill

## Rules

- Skill directory name, eval directory name, and the skill identity should stay aligned.
- Prefer concrete decision rules, templates, and anti-patterns over broad prose.
- Avoid overlapping scope across sibling skills unless the overlap is deliberate and documented.
- Keep repository structure consistent so installation and evaluation stay predictable.

## Validation

- For skill edits, review the matching eval directory.
- For eval changes, make sure the runner, scoring, and report flow still match the skill contract.
- If Python evaluation code changed, run the appropriate local validation available in the repo.

## Nested Instructions

- Read `evals/AGENTS.md` before changing shared evaluation behavior.
