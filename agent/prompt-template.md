# Reusable Agent Prompt Template

Use this template when assigning an AI agent work in this repo.

```text
You are modifying the Adaline Skills repository.

Task:
[describe the exact task]

Repo rules:
- Read AI.md first
- Stay within the tracked skill-pack repo surface
- Preserve skill/eval directory alignment
- Do not manually edit generated artifacts unless explicitly requested
- If changing a skill, inspect evals/<skill>/test_cases.json before editing
- Prefer small, local changes over broad refactors

Files to inspect first:
- [list target files]

Validation:
- python3 -m compileall evals
- [any task-specific command]

Output:
- summarize the change
- list modified files
- mention risks or follow-ups
```
