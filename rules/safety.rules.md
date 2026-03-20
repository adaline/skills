# Safety Rules

## Forbidden Operations

- Do not change benchmark claims without rerunning the underlying evals.
- Do not manually edit `results.json` and present it as generated output.
- Do not widen a skill’s scope without considering overlap with other skills.
- Do not use unrelated untracked folders in the workspace as if they are part of this repo.

## Safe Change Rules

- Keep behavior changes local to one skill whenever possible.
- If a skill changes meaningfully, update:
  - the skill body
  - the matching eval corpus
  - any README text affected by the change

## Agent Safety Rules

- Read the matching eval directory before changing a skill.
- Preserve baseline-vs-treatment comparability.
- Prefer additive comments and docs over refactors unless requested.
- If a change would alter public install paths or skill names, stop and treat it as a breaking change.

## Validation Rules

- After Python edits, run:
  - `python3 -m compileall evals`
- After documentation-driven behavior changes, rerun the affected eval harness if possible.
