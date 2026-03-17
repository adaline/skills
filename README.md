# Adaline Skills

Production-ready agent skills for [skills.sh](https://skills.sh). Install and use in one command.

## Install

```bash
npx skills add https://github.com/adaline/skills --skill prompt-engineering
```

## What this gives you

- **Instant fixes** — 5 copy-paste patterns that improve any prompt in under a minute
- **Decision engine** — IF/THEN rules for output schema, few-shot, chain-of-thought, grounding
- **Templates** — 6 ready-to-use prompt templates (system, classification, CoT, extraction, code, self-critique)
- **Anti-patterns** — Hard rules (e.g. never "be helpful and accurate", never >7 unstructured rules)
- **Debugging playbook** — Symptom → root cause → fix table
- **Review checklist** — 10-point rubric with scoring

## Skills

### prompt-engineering

Write, review, debug, and refactor LLM prompts. Covers system/user prompts, few-shot, chain-of-thought, structured output, hallucination fixes, and instruction-following. Includes references for advanced patterns (multi-turn, tool-use, guardrails) and a full review rubric.

## Before vs After

**Before** (vague, no format):
```
You are a helpful assistant. Look at this code and find problems.
```

**After** (scoped role, output schema, rules, edge cases):
```
You are a senior backend engineer reviewing Python code for production readiness.

## Task
Identify defects that would cause bugs, security vulnerabilities, or performance issues.

## Output Format
Return a JSON array. Each item: { "line": int, "severity": "critical"|"warning", "category": "...", "issue": "string", "fix": "string" }

## Rules
1. Only flag production-impact issues — ignore style
2. If no issues found, return []
## Edge Cases
- If not Python: return [{"error": "Expected Python code"}]
```

Same prompt, 60 seconds of edits — output quality jumps from inconsistent to reliable.

## Why this exists

Most prompt advice is generic. This skill is an internal playbook: rules, templates, decision tables, and a debugging map. Built for agents and developers who need structure, not blog posts.

## License

Apache-2.0. See [LICENSE](LICENSE).
