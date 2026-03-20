# Public Interface Pattern

This repo does not expose an HTTP API. Its public interface is file-based.

The stable external contract is:

- root `README.md`
- each skill’s `SKILL.md` frontmatter
- each skill’s section layout
- each eval directory’s input/output artifact contract

## Rules

- Treat `SKILL.md` frontmatter as the repo’s public API for agents.
- The `description` field must describe what the skill does, when to use it, and what it does not cover.
- Keep the skill directory name, skill identity, and eval directory name aligned.
- If the public usage surface changes, update the README and matching evals in the same PR.

## Do

- Use root-level skill directories with clear single-purpose names.
- Keep install and usage guidance in `README.md`.
- Keep each skill self-contained and predictable.

## Don't

- Hide the primary behavior contract in a reference file only.
- Change skill naming conventions casually.
- Split one skill’s public contract across multiple unrelated directories.

## Real Example From Repo

From [prompt-engineering/SKILL.md](/Users/ankit/Desktop/Adaline/prompt-engineering/SKILL.md):

```md
---
name: prompt-engineering
description: >-
  Write, review, debug, and refactor LLM prompts ...
---
```

This is the actual activation surface for external agents.

## Correct Way To Implement

When adding a new skill:

1. Create `<skill-name>/SKILL.md`
2. Use frontmatter with `name` matching the directory name
3. Make `description` explicit about:
   - artifacts
   - tasks
   - failure modes
   - exclusions

## Copy-Paste Template

```md
---
name: your-skill-name
description: >-
  Explain what this skill does. Use when the user is working on these concrete
  tasks or seeing these failure modes. Does NOT cover adjacent topics owned by
  other skills.
---
```
