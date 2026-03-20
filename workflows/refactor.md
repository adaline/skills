# Workflow: Refactor Safely

## Goal

Improve clarity or consistency without changing business behavior or benchmark meaning.

## Steps

1. Identify whether the refactor is:
   - documentation-only
   - readability-only Python cleanup
   - structural refactor

2. Prefer the first two by default.
   - this repo values clarity more than deep abstraction

3. If refactoring eval scripts:
   - preserve file names
   - preserve artifact names
   - preserve execution order
   - preserve baseline-vs-treatment semantics

4. If refactoring skills:
   - preserve frontmatter shape
   - preserve section intent
   - do not silently change ownership boundaries between skills

5. Validate with compile-only checks and rerun evals if behavior may have shifted.

## What not to break

- reproducibility
- score interpretation
- public install paths

## Where to look first

- `patterns/service-pattern.md`
- `patterns/testing-pattern.md`
- `rules/architecture.rules.md`
