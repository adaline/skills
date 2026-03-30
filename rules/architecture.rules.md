# Architecture Rules

## Layer Boundaries

- Root skill directories are the product surface.
- `references/` are supporting materials for the matching skill only.
- `evals/<skill>/` belongs to the matching root skill and should not depend on sibling skills.
- `README.md` describes repo-level behavior; it should not carry skill-specific deep detail that belongs in `SKILL.md`.

## Invariants

- Skill directory name and eval directory name must stay aligned.
- `run_all.py` must run `runner.py` before `scoring.py`, and `scoring.py` before `report.py`.
- `runner.py` must be the only producer of `results.json`.
- `scoring.py` must be the only producer of `scores.json`.

## Dependency Rules

- Eval scripts may depend on `openai`, standard library modules, and local JSON/Markdown files.
- Do not introduce cross-eval imports unless you are intentionally creating a shared library.
- Do not make a skill depend on generated artifacts from another skill’s eval directory.

## Migration Rules

- If you add a new skill, create the root skill package first, then the matching eval directory.
- If you rename a skill, update all three together:
  - root directory
  - frontmatter `name`
  - `evals/<skill>/`

## Forbidden Moves

- No business logic changes hidden inside “documentation” PRs.
- No conversion of generated outputs into manually curated source files without documentation.
- No broad DRY refactor of all eval scripts unless explicitly requested.
