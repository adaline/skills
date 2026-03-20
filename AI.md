# Adaline Skills Agent Guide

This repository is not an application server or SaaS monolith. It is a public skill pack for AI coding agents, plus an evaluation harness that measures whether each skill materially improves outputs.

Agents working in this repo should treat it as a documentation-and-evaluation system with strict naming and path invariants.

## System Overview

The repo has four core layers:

1. **Public skill packages** at the repo root
   - `prompt-engineering/`
   - `llm-evaluation/`
   - `ai-observability/`
   - `ai-safety-guardrails/`
   - `agent-testing/`
   - `prompt-deployment/`
   - Each skill package is the installable product: `SKILL.md` plus `references/`.

2. **Evaluation harnesses** under `evals/`
   - One eval directory per skill.
   - Each harness runs the same experiment:
     - baseline run without skill
     - treatment run with `SKILL.md` injected as system prompt
     - scoring using rule-based signal matching and LLM-as-judge
     - human-readable report generation

3. **Repo-level benchmark reporting**
   - `evals/BENCHMARKS.md` summarizes quality deltas across all skills.
   - `scores.json` files are the persisted score outputs used to support benchmark claims.

4. **Agent-operability docs** added by this branch
   - `patterns/`, `rules/`, `examples/`, `workflows/`, `agent/`, and `project_map.json`
   - These files tell an autonomous agent how to navigate and modify the repo safely.

## Architecture Breakdown

### Skill Layer

Each root skill directory is a standalone knowledge module.

- `SKILL.md` is the canonical interface exposed to external agents.
- `references/` holds deeper material that supports the skill without bloating the main entrypoint.

The skill body follows a stable shape:

- frontmatter (`name`, `description`)
- `How to Respond`
- `Instant Fixes`
- `Decision Engine`
- `Templates`
- deeper sections and references

### Evaluation Layer

Each `evals/<skill>/` directory is a self-contained test pipeline.

- `test_cases.json`: scenario corpus
- `runner.py`: produces baseline vs with-skill outputs
- `scoring.py`: computes rule-based and judge-based scores
- `report.py`: prints a readable summary
- `run_all.py`: orchestration entrypoint

There is intentionally no shared Python library today. The harness logic is duplicated per skill and customized mainly through the judge prompt and dataset.

### Persistence Layer

There is no database.

The repo uses file-backed persistence:

- source inputs: `SKILL.md`, `references/*.md`, `test_cases.json`
- generated artifacts: `results.json`
- benchmark artifacts: `scores.json`

This is important: agents should think in terms of file contracts, not services or migrations.

## Data Flow

### Skill Authoring Flow

1. Edit `SKILL.md` in the target root skill directory.
2. Add or update supporting material in `references/` if the main skill becomes too long.
3. Update `evals/<skill>/test_cases.json` if the skill’s behavior surface changes.
4. Rerun the eval harness for that skill.
5. If benchmark claims changed, update `evals/BENCHMARKS.md`.

### Eval Execution Flow

1. `run_all.py` calls `runner.py`
2. `runner.py` loads `test_cases.json` and the matching `SKILL.md`
3. `runner.py` runs each case twice:
   - without system prompt injection
   - with the skill injected as system prompt
4. Results are written to `results.json`
5. `scoring.py` reads `results.json`
6. `scoring.py` computes:
   - rule-based score from `expected_signals`
   - LLM-as-judge score with a skill-specific judging prompt
7. Scores are written to `scores.json`
8. `report.py` reads those artifacts and prints deltas and heuristics

## Key Modules and Responsibilities

- [README.md](/Users/ankit/Desktop/Adaline/README.md)
  Public repo entrypoint and install guidance.

- [prompt-engineering/SKILL.md](/Users/ankit/Desktop/Adaline/prompt-engineering/SKILL.md)
  Best example of a skill package with rich, copy-paste operational guidance.

- [evals/prompt-engineering/runner.py](/Users/ankit/Desktop/Adaline/evals/prompt-engineering/runner.py)
  Clearest version of the eval runner pattern.

- [evals/prompt-engineering/scoring.py](/Users/ankit/Desktop/Adaline/evals/prompt-engineering/scoring.py)
  Clearest version of the scoring pattern with slightly better readability than the compressed variants.

- [evals/BENCHMARKS.md](/Users/ankit/Desktop/Adaline/evals/BENCHMARKS.md)
  Cross-skill benchmark summary and evaluation methodology.

## Where To Do What

- Add or refine end-user guidance:
  edit the relevant root `SKILL.md`

- Add deeper examples or supporting detail:
  edit `references/*.md`

- Change how a skill is tested:
  edit `evals/<skill>/test_cases.json`, `runner.py`, `scoring.py`, or `report.py`

- Change public positioning:
  edit `README.md`

- Add a new skill:
  create a new root skill directory and a matching `evals/<skill>/` harness

## Core Invariants

- Root skill directory name must match the logical skill identity.
- `evals/<skill>/` must use the exact same skill name as the root directory.
- `runner.py` must compare the same user input with and without the skill injected.
- `scoring.py` must read `results.json` produced by the matching runner.
- `report.py` assumes `scores.json` exists and reflects the same run.
- `results.json` is generated output, not source of truth.

## Anti-Patterns To Avoid

- Do not rename a skill directory without updating the matching eval directory and all references.
- Do not change benchmark numbers by hand to “make docs match.”
- Do not add guidance to multiple skills when one skill clearly owns the topic.
- Do not aggressively DRY the eval harnesses unless you are intentionally introducing a shared library with strong tests. Today, duplication is part of the repo shape.
- Do not treat the surrounding untracked workspace as part of this repo’s architecture. The tracked repo surface is the skill pack and eval harness only.

## Safe Modification Guidelines

- Prefer editing one skill at a time.
- If changing skill guidance, update the eval corpus in the same PR.
- If changing eval code, preserve the baseline-vs-treatment comparison contract.
- Keep generated artifacts reproducible; do not add hidden side effects.
- When uncertain, inspect `prompt-engineering` first. It is the most readable reference implementation in this repo.

## Critical Paths

- Public installability depends on root skill package layout.
- Public credibility depends on `evals/` staying consistent with the skills they measure.
- Benchmark claims depend on `scores.json` and `evals/BENCHMARKS.md` remaining honest and reproducible.

## Known Inconsistencies

- `prompt-engineering` eval scripts are formatted more readably than the other skill eval scripts.
- Python eval logic is duplicated across skills instead of shared through a package.
- The repo is optimized for shipping content quickly, not for minimizing duplication.

Agents should preserve behavior while improving clarity, unless a user explicitly asks for architectural refactoring.
