# Contributing to Adaline Skills

Thanks for contributing.

This repo is not a general AI prompt collection. Each skill must be an operational playbook for agents: decision rules, copy-paste templates, debugging paths, and clear boundaries about when the skill should and should not trigger.

## Contribution Standards

- Treat the `description` field in `SKILL.md` as the activation surface. It must say what the skill does, when to use it, and what it does not cover.
- Keep skills non-overlapping. If a topic belongs to another skill, cross-link to it instead of duplicating guidance.
- Prefer concrete rules over theory. Every major section should end in a template, checklist, anti-pattern, or decision rule.
- Keep `SKILL.md` lean. Move catalogs, longer examples, and scoring rubrics into `references/`.
- If you add or change a skill, update the matching `evals/<skill>/test_cases.json` so the public benchmark still reflects the current skill.

## Repo Layout

- `<skill>/SKILL.md`: the installable skill
- `<skill>/references/`: optional deeper references used on demand
- `evals/<skill>/`: evaluation harness and test corpus for that skill
- `scripts/validate_repo.py`: structural validator used in CI
- `template/SKILL.md`: starting point for new skill proposals

## Local Validation

Run this before opening a PR:

```bash
python3 scripts/validate_repo.py
python3 -m compileall scripts evals
```

If you changed evaluation prompts, scoring logic, or the skill body in a meaningful way, also rerun the relevant benchmark locally:

```bash
cd evals/<skill-name>
python3 run_all.py
```

## Pull Request Expectations

- Keep changes scoped. One PR should usually focus on one skill, one repo-level improvement, or one eval-system change.
- Explain activation changes explicitly: what new prompts should trigger, and what should stop triggering.
- If you tighten or broaden a skill boundary, call that out in the PR description.
- Do not rename published skill IDs unless the repo owner explicitly approves a breaking change.

## Adding a New Skill

1. Start from `template/SKILL.md`.
2. Create a directory named exactly like the skill `name`.
3. Add `references/` only if the core skill becomes too long or needs reusable artifacts.
4. Add a matching `evals/<skill>/` harness and test corpus.
5. Run `python3 scripts/validate_repo.py`.
