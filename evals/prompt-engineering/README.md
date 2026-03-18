# Prompt-engineering skill eval

Local harness: run test cases with and without the skill, score outputs, print report.

## Setup

```bash
cd evals/prompt-engineering
pip install openai
export OPENAI_API_KEY=sk-...
```

Optional: `export OPENAI_API_BASE=https://...` for OpenAI-compatible endpoints.  
Optional: `export EVAL_MODEL=gpt-4o` (default: `gpt-4o-mini`).

## Run

Full pipeline (runner → scoring → report):

```bash
python run_all.py
```

Or step by step:

```bash
python runner.py    # writes results.json
python scoring.py   # writes scores.json
python report.py    # prints report to stdout
```

## Outputs

| File | Description |
|------|-------------|
| `results.json` | Raw LLM outputs (with/without skill) per case |
| `scores.json` | Rule-based and LLM-judge scores per case |
| Report (stdout) | Per-case deltas, averages, worst cases, no-improvement cases, SKILL.md improvement suggestions |

## Test cases

Edit `test_cases.json`. Each case: `id`, `category`, `input`, `expected_signals` (list of substrings that should appear in a good response).
