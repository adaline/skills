# Adaline Skills

Public skill pack for AI coding agents with an evaluation harness that measures whether each skill improves outputs.

## Repo Structure

```
<skill-name>/           # Each root dir is an installable skill package
  SKILL.md              # The skill itself (frontmatter + operational guidance)
  references/           # Supporting material (patterns, checklists)

evals/<skill-name>/     # Matching eval pipeline per skill
  test_cases.json       # Input + expected signals
  runner.py             # Baseline vs with-skill comparison
  scoring.py            # Rule-based + LLM-as-judge scoring
  report.py             # Human-readable summary
  run_all.py            # Orchestration entrypoint
```

## Skills

| Skill | Purpose |
|-------|---------|
| `prompt-engineering` | Write, review, debug, refactor LLM prompts |
| `llm-evaluation` | Design judge prompts, scoring rubrics, eval pipelines |
| `ai-observability` | Tracing, logging, cost monitoring for LLM apps |
| `ai-safety-guardrails` | Content moderation, jailbreak prevention, PII detection |
| `agent-testing` | Multi-step agent workflow testing, tool call validation |
| `prompt-deployment` | Prompt versioning, A/B testing, rollback procedures |

## Key Invariants

- Skill directory name = eval directory name = frontmatter `name` field
- `SKILL.md` is the product; `evals/` is the proof
- Runner compares identical user input with vs without skill as system prompt
- `results.json` and `scores.json` are generated artifacts — never hand-edit
- Eval stages run sequentially: runner -> scoring -> report

## Conventions

- Skill directories: `kebab-case`
- Python: `snake_case` vars/functions, `UPPER_SNAKE_CASE` constants
- JSON keys: `snake_case`
- Each skill follows: frontmatter, How to Respond, Instant Fixes, Decision Engine, Templates

## Common Tasks

- **Edit a skill**: modify `<skill>/SKILL.md`, then update `evals/<skill>/test_cases.json` if behavior changed
- **Add a skill**: create `<skill>/SKILL.md` + `references/`, then create matching `evals/<skill>/` harness
- **Run evals**: `cd evals/<skill> && OPENAI_API_KEY=<key> python run_all.py`
- **Validate Python**: `python3 -m compileall evals`

## Do Not

- Rename a skill directory without updating the matching eval directory and all references
- Edit `results.json` or `scores.json` by hand
- Change benchmark numbers without rerunning evals
- Broaden a skill's scope without checking overlap with sibling skills
