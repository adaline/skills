# Adaline Skills

Production-ready agent skills for AI developers. Each skill is an opinionated playbook — rules, templates, decision tables, and debugging maps — designed for agents and developers who need structure, not blog posts.

## Install

```bash
npx skills add adaline/skills
```

Install a single skill:

```bash
npx skills add https://github.com/adaline/skills --skill <skill-name>
```

## Start Here

Use the narrowest skill that matches the work:

- `prompt-engineering`: writing, rewriting, or debugging prompts and prompt templates
- `llm-evaluation`: building ship gates, eval suites, judge prompts, and regression tests
- `ai-observability`: instrumenting runtime traces, logs, dashboards, alerts, and incident response
- `ai-safety-guardrails`: blocking jailbreaks, harmful content, prompt injection, and PII leakage
- `agent-testing`: validating tool calls, workflow steps, and loop termination in agent systems
- `prompt-deployment`: versioning, rolling out, comparing, and rolling back prompts in production

## Why this repo is different

- **Opinionated, not generic** — every skill has hard boundaries and anti-patterns
- **Eval-backed** — every published skill has a matching `evals/<skill>/` harness
- **Operational** — templates, decision rules, and debugging paths come before theory
- **Public-repo ready** — validation, contribution rules, support, and security policies are part of the repo

## Skills

| Skill | What it does |
|-------|-------------|
| **[prompt-engineering](prompt-engineering/)** | Write, review, debug, and refactor LLM prompts. System/user prompts, few-shot, chain-of-thought, structured output, hallucination fixes. |
| **[llm-evaluation](llm-evaluation/)** | Design LLM-as-judge prompts, scoring rubrics, pairwise comparison, bias reduction, and evaluation pipelines. |
| **[ai-observability](ai-observability/)** | Set up tracing, spans, structured logging, latency tracking, cost monitoring, and anomaly detection for LLM apps. |
| **[ai-safety-guardrails](ai-safety-guardrails/)** | Build content moderation, jailbreak prevention, input validation, output filtering, PII detection, and refusal patterns. |
| **[agent-testing](agent-testing/)** | Test multi-step agent workflows, validate tool calls, check state management, and prevent infinite loops. |
| **[prompt-deployment](prompt-deployment/)** | Version prompts, manage rollouts, A/B test prompt variants, and implement rollback procedures. |

## Example prompts

- `Help me rewrite this system prompt so the model stops rambling and returns JSON.`
- `Build a regression eval for my support bot before I ship a prompt change.`
- `Add tracing and cost telemetry to my LLM pipeline and tell me what to alert on.`
- `Block prompt injection and PII leakage in this workflow.`
- `Write tests to ensure my agent chooses the right tool and stops within 5 steps.`
- `Roll out prompt v2 behind a flag and give me an instant rollback plan.`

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

Agents working in this repo should start with [CLAUDE.md](CLAUDE.md) for project context, then check [rules/](rules/) for invariants.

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

## Public Repo Standards

- Read [CONTRIBUTING.md](CONTRIBUTING.md) before opening a PR
- Use [SUPPORT.md](SUPPORT.md) for support paths
- Use [SECURITY.md](SECURITY.md) for private vulnerability disclosure
- Repository structure is checked in CI by `scripts/validate_repo.py`

## License

Apache-2.0. See [LICENSE](LICENSE).
