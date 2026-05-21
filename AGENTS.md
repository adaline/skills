# Adaline Skills

## What is Adaline

Adaline is the platform to instrument, improve, define behaviors for, monitor, prompt, evaluate, and administer AI agents. It solves the AI Development Lifecycle (ADLC) for product and engineering teams. Core surfaces: Instrument (send traces/spans), Monitor (analyze quality/performance/cost), Prompt (build/test/deploy prompts), Evaluate (test at scale with datasets and evaluators), Improve (optimization cycles, synthetic datasets, and auto evaluators), Behaviors (semantic search, pattern detection, and behavior maps), and Admin (API keys, provider configuration, billing, workspace settings).

## What this repo is

This repo contains skills — structured instruction sets that AI coding agents read as context to integrate applications with the Adaline platform. Each skill covers one Adaline feature area. Skills are consumed by Cursor, Claude Code, Codex, Windsurf, and any agent that reads SKILL.md files.

## Skills

| Skill | What it does | Integration approaches |
|-------|-------------|----------------------|
| adaline-integration | Master guide — routes to the right skill based on runtime and goals | Overview of all approaches |
| adaline-logs | Send traces and spans for observability | REST API, TypeScript SDK, Python SDK |
| adaline-deployments | Fetch deployed prompt snapshots at runtime | REST API, TypeScript SDK, Python SDK |
| adaline-prompts | Create and manage prompts programmatically | REST API |
| adaline-datasets | Build and manage evaluation datasets | REST API |
| adaline-evaluators | Create evaluators (LLM-judge, JS, text-matcher, cost, latency, length) | REST API |
| adaline-evaluations | Run evaluations, check status, analyze results | REST API |
| adaline-providers | List configured AI providers and available models | REST API |

Start with adaline-integration — it guides which skills to adopt and in what order.

## Repository structure

```
skills/                          # All installable skill packages
  <skill-name>/
    SKILL.md                     # The skill (YAML frontmatter + instructions)
    references/                  # Supporting docs per integration approach
      api.md                     # REST API reference (all skills)
      typescript-sdk.md          # TypeScript SDK reference (logs, deployments)
      python-sdk.md              # Python SDK reference (logs, deployments)

scripts/
  validate_skills.py             # CI validation — checks frontmatter, naming, structure
  requirements.txt               # pyyaml

.claude-plugin/
  plugin.json                    # Plugin metadata (name, version, description)
  marketplace.json               # Marketplace listing for plugin distribution
```

## Skill file format

Every SKILL.md has YAML frontmatter followed by markdown content:

```
---
name: skill-name
description: "10-500 chars. What it does and when to use it."
---

# Skill Name

## Concepts
...
## Prerequisites
...
## [Approach-specific sections]
...
## Best Practices
...
```

Skill files are read by AI agents as context, not rendered in browsers.

## Authoring rules

- No markdown links — do not use [text](url) syntax. Write plain filenames and URLs as literal text.
- Use relative paths from skill root — reference files as: See references/api.md
- Supplementary docs go in references/ subdirectory
- Skill directory name must exactly match the frontmatter name field
- Names use kebab-case (lowercase letters, digits, hyphens)
- Description must be 10-500 characters

## Validation

```
pip install pyyaml
python3 scripts/validate_skills.py
```

Checks: SKILL.md exists, valid YAML frontmatter, name and description present, kebab-case naming, name matches directory, description length 10-500 chars.

## Adding a new skill

1. Create skills/<skill-name>/SKILL.md with valid frontmatter
2. Create skills/<skill-name>/references/ with at least api.md
3. Run python3 scripts/validate_skills.py to verify
4. Add the skill to the table in this file and in README.md
