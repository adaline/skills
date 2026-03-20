# Adaline Skills

Production-ready agent skills for AI developers. Each skill is an opinionated playbook — rules, templates, decision tables, and debugging maps — designed for agents and developers who need structure, not blog posts.

## Install

```bash
npx skills add https://github.com/adaline/skills --skill <skill-name>
```

## Skills

| Skill | What it does |
|-------|-------------|
| **[prompt-engineering](prompt-engineering/)** | Write, review, debug, and refactor LLM prompts. System/user prompts, few-shot, chain-of-thought, structured output, hallucination fixes. |
| **[llm-evaluation](llm-evaluation/)** | Design LLM-as-judge prompts, scoring rubrics, pairwise comparison, bias reduction, and evaluation pipelines. |
| **[ai-observability](ai-observability/)** | Set up tracing, spans, structured logging, latency tracking, cost monitoring, and anomaly detection for LLM apps. |
| **[ai-safety-guardrails](ai-safety-guardrails/)** | Build content moderation, jailbreak prevention, input validation, output filtering, PII detection, and refusal patterns. |
| **[agent-testing](agent-testing/)** | Test multi-step agent workflows, validate tool calls, check state management, and prevent infinite loops. |
| **[prompt-deployment](prompt-deployment/)** | Version prompts, manage rollouts, A/B test prompt variants, and implement rollback procedures. |

## What each skill gives you

Every skill follows the same structure:

- **Instant fixes** — 5-7 copy-paste patterns that improve output in under a minute
- **Decision engine** — IF/THEN rules for choosing the right technique
- **Templates** — Ready-to-use, copy-paste configurations and prompts
- **Debugging playbook** — Symptom → root cause → fix mapping
- **Anti-patterns** — Hard rules on what to never do
- **Review checklist** — 10-point scoring rubric

## Evaluation

Every skill is tested with an automated evaluation harness (`evals/`). Each eval compares LLM output **with** and **without** the skill injected as a system prompt, using both rule-based signal matching and LLM-as-judge scoring.

```bash
cd evals/<skill-name>
export OPENAI_API_KEY=<key>
python run_all.py
```

## AI Agent Navigation

If you are an autonomous agent or are preparing one to work in this repo, start here:

- [AI.md](/Users/ankit/Desktop/Adaline/AI.md)
- [project_map.json](/Users/ankit/Desktop/Adaline/project_map.json)
- [agent/claude.md](/Users/ankit/Desktop/Adaline/agent/claude.md)

## Repository structure

```
<skill-name>/
  SKILL.md                       # The skill itself
  references/
    patterns.md                  # Advanced domain patterns
    review-checklist.md          # Scoring rubric

evals/<skill-name>/
  test_cases.json                # Input + expected signals
  runner.py                      # Run with/without skill
  scoring.py                     # Rule-based + LLM-as-judge
  report.py                      # Print evaluation report
  run_all.py                     # Orchestrate full eval
```

## License

Apache-2.0. See [LICENSE](LICENSE).
