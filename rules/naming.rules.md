# Naming Rules

## Skills

- Skill directories use `kebab-case`
- `SKILL.md` frontmatter `name` must use the same `kebab-case`
- Eval directories must use the same name as the root skill directory

Examples:

- `prompt-engineering/`
- `evals/prompt-engineering/`
- `name: prompt-engineering`

## Python

- Constants use `UPPER_SNAKE_CASE`
- Variables and functions use `snake_case`
- File names use `snake_case.py`

Examples from repo:

- `EVALS_DIR`
- `RESULTS_PATH`
- `rule_based_score`
- `get_client`

## JSON

- Test case IDs are short stable strings like `pw_1`, `pd_2`
- Keys use `snake_case`
- Keep benchmark keys stable across skills:
  - `expected_signals`
  - `output_without_skill`
  - `output_with_skill`
  - `rule_based`
  - `llm_judge`

## Markdown

- Top-level repo docs use Title Case headings
- Skill headings should stay operational and scannable
- Prefer stable section names across skills where possible
