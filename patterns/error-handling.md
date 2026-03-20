# Error Handling Pattern

The repo uses a simple fail-fast style in Python.

## Rules

- Validate required environment upfront.
- Print actionable failures to `stderr`.
- Exit non-zero immediately when a prerequisite is missing.
- Treat LLM-as-judge failures as best-effort: fallback to `0.0` instead of crashing the full scoring pass.

## Do

- Use `sys.exit(1)` after missing dependency or missing env checks.
- Keep error messages short and actionable.
- Preserve artifact order assumptions by failing early when required inputs are missing.

## Don't

- Swallow setup failures silently.
- Continue scoring when `results.json` is missing.
- Throw opaque stack traces for predictable operator errors like missing API keys.

## Real Examples From Repo

From [evals/prompt-engineering/runner.py](/Users/ankit/Desktop/Adaline/evals/prompt-engineering/runner.py):

```python
if not api_key:
    print("Set OPENAI_API_KEY", file=sys.stderr)
    sys.exit(1)
```

From [evals/ai-observability/scoring.py](/Users/ankit/Desktop/Adaline/evals/ai-observability/scoring.py):

```python
except Exception:
    pass
return 0.0
```

The first is fail-fast setup validation. The second is best-effort judge fallback.

## Correct Way To Implement

- Required setup failures:
  fail immediately
- Optional quality-enhancement failures:
  degrade gracefully

## Copy-Paste Template

```python
import sys

def require_env(name: str, value: str | None) -> str:
    if not value:
        print(f"Set {name}", file=sys.stderr)
        sys.exit(1)
    return value
```
