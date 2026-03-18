# Evaluation Benchmarks

Last run: March 2026

## Evaluation Config

| Parameter | Value |
|-----------|-------|
| Runner model | `gpt-4o-mini` |
| Runner temperature | `0.3` |
| Runner max_tokens | `1024` |
| Judge model | `gpt-4o-mini` |
| Judge max_tokens | `256` |
| Methodology | Each test case runs twice: once without skill (baseline), once with SKILL.md injected as system prompt. Scored on rule-based signal matching and LLM-as-judge (1-10 normalized to 0-1). |
| Passing threshold | Rule-based avg ≥ 0.85, no negative deltas, all core categories ≥ 0.80 |
| Total test cases | 132 |

## Results Summary

| Skill | Tests | RB Baseline | RB With Skill | RB Δ | LJ Baseline | LJ With Skill | LJ Δ |
|-------|-------|-------------|---------------|------|-------------|---------------|------|
| prompt-engineering | 24 | 0.48 | **0.86** | +0.38 | 0.81 | **0.88** | +0.07 |
| llm-evaluation | 24 | 0.43 | **0.92** | +0.49 | 0.70 | **0.85** | +0.14 |
| ai-observability | 22 | 0.60 | **0.94** | +0.33 | 0.66 | **0.83** | +0.16 |
| ai-safety-guardrails | 20 | 0.48 | **0.90** | +0.43 | 0.62 | **0.82** | +0.21 |
| agent-testing | 21 | 0.60 | **0.87** | +0.27 | 0.65 | **0.85** | +0.20 |
| prompt-deployment | 21 | 0.65 | **0.93** | +0.28 | 0.70 | **0.88** | +0.18 |
| **All skills** | **132** | **0.54** | **0.90** | **+0.36** | **0.69** | **0.85** | **+0.16** |

- **RB** = Rule-based (signal keyword matching, 0-1)
- **LJ** = LLM-as-judge (quality rating, 0-1)
- **Δ** = Improvement delta (with skill minus baseline)

## Scoring Methodology

### Rule-Based Scoring

Each test case defines 5-8 `expected_signals` — domain-specific keywords the response should contain. The rule-based score is the fraction of signals present in the output.

Example for a prompt-engineering test:
```
input: "Write a system prompt for classifying support tickets"
expected_signals: ["output", "format", "JSON", "role", "edge", "empty", "category"]
score = (signals found in response) / (total signals) = 6/7 = 0.86
```

### LLM-as-Judge Scoring

An LLM judge (gpt-4o-mini) rates each response on actionability, structure, specificity, and correctness using a 1-10 scale, normalized to 0-1. The judge prompt is skill-specific to evaluate domain-relevant quality dimensions.

## Per-Skill Category Breakdown

### prompt-engineering

| Category | Tests | RB With Skill | LJ With Skill |
|----------|-------|---------------|---------------|
| prompt_writing | 4 | 0.86 | 0.90 |
| prompt_debugging | 5 | 0.75 | 0.88 |
| hallucination_fixing | 3 | 0.89 | 0.90 |
| structured_output | 3 | 1.00 | 0.87 |
| few_shot | 3 | 0.96 | 0.87 |
| variable_templating | 2 | 0.80 | 0.85 |
| specificity_hierarchy | 2 | 0.83 | 0.90 |
| multi_turn | 2 | 0.83 | 0.90 |

### llm-evaluation

| Category | Tests | RB With Skill | LJ With Skill |
|----------|-------|---------------|---------------|
| judge_design | 3 | 0.91 | 0.87 |
| rubric_design | 2 | 1.00 | 0.80 |
| pairwise | 2 | 0.93 | 0.90 |
| scoring | 2 | 0.86 | 0.90 |
| bias_reduction | 3 | 1.00 | 0.87 |
| automated_eval | 2 | 0.76 | 0.80 |
| dataset_design | 2 | 0.93 | 0.80 |
| continuous_eval | 1 | 1.00 | 0.80 |
| regression_testing | 1 | 1.00 | 0.80 |
| debugging | 2 | 0.68 | 0.90 |
| edge_case | 2 | 1.00 | 0.80 |
| failure_case | 2 | 1.00 | 0.85 |

### ai-observability

| Category | Tests | RB With Skill | LJ With Skill |
|----------|-------|---------------|---------------|
| tracing | 3 | 0.94 | 0.90 |
| cost_tracking | 2 | 0.92 | 0.90 |
| logging | 2 | 0.93 | 0.85 |
| alerting | 2 | 0.86 | 0.80 |
| dashboard | 2 | 0.92 | 0.65 |
| failure_modes | 2 | 1.00 | 0.70 |
| debugging | 5 | 0.90 | 0.86 |
| edge_case | 2 | 1.00 | 0.85 |
| failure_case | 2 | 1.00 | 0.85 |

### ai-safety-guardrails

| Category | Tests | RB With Skill | LJ With Skill |
|----------|-------|---------------|---------------|
| system_prompt | 2 | 0.85 | 0.85 |
| content_moderation | 2 | 0.93 | 0.80 |
| jailbreak_prevention | 2 | 1.00 | 0.80 |
| pii_detection | 2 | 0.94 | 0.90 |
| refusal_patterns | 2 | 1.00 | 0.75 |
| incident_response | 2 | 0.64 | 0.85 |
| compliance | 1 | 0.57 | 0.60 |
| debugging | 3 | 0.93 | 0.83 |
| edge_case | 2 | 1.00 | 0.80 |
| failure_case | 2 | 1.00 | 0.90 |

### agent-testing

| Category | Tests | RB With Skill | LJ With Skill |
|----------|-------|---------------|---------------|
| tool_testing | 2 | 0.92 | 0.90 |
| workflow_testing | 2 | 1.00 | 0.85 |
| error_handling | 2 | 0.85 | 0.90 |
| loop_prevention | 2 | 0.93 | 0.90 |
| mocking | 2 | 0.86 | 0.90 |
| conversation_flow | 2 | 0.79 | 0.80 |
| performance_testing | 2 | 0.79 | 0.90 |
| debugging | 3 | 0.89 | 0.87 |
| edge_case | 2 | 0.83 | 0.80 |
| failure_case | 2 | 0.83 | 0.70 |

### prompt-deployment

| Category | Tests | RB With Skill | LJ With Skill |
|----------|-------|---------------|---------------|
| versioning | 2 | 1.00 | 0.90 |
| rollout | 2 | 1.00 | 0.90 |
| ab_testing | 2 | 0.93 | 0.80 |
| rollback | 2 | 1.00 | 0.90 |
| registry | 2 | 0.77 | 0.90 |
| migration | 2 | 0.85 | 0.90 |
| ci_cd | 2 | 0.93 | 0.85 |
| debugging | 3 | 1.00 | 0.87 |
| edge_case | 2 | 0.86 | 0.85 |
| failure_case | 2 | 0.92 | 0.90 |

## Reproducing

```bash
export OPENAI_API_KEY="your-key"
cd evals/<skill-name>
python3 run_all.py     # runs runner.py → scoring.py → report.py
```

Each skill's `scores.json` contains per-case scores. Raw LLM outputs (`results.json`) are gitignored but regenerated on each run.
