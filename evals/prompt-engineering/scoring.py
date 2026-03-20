#!/usr/bin/env python3
"""
Score outputs: rule-based (expected signals) and LLM-as-judge (1-10).
Reads results.json, writes scores.json.
"""
import json
import os
import re
import sys
from pathlib import Path

try:
    from openai import OpenAI
except ImportError:
    print("Install openai: pip install openai", file=sys.stderr)
    sys.exit(1)

EVALS_DIR = Path(__file__).resolve().parent
RESULTS_PATH = EVALS_DIR / "results.json"
SCORES_PATH = EVALS_DIR / "scores.json"

MODEL = os.environ.get("EVAL_MODEL", "gpt-4o-mini")
JUDGE_MAX_TOKENS = 256


def get_client():
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        print("Set OPENAI_API_KEY", file=sys.stderr)
        sys.exit(1)
    base_url = os.environ.get("OPENAI_API_BASE")
    return OpenAI(api_key=api_key, base_url=base_url.rstrip("/") if base_url else None)


def rule_based_score(output: str, expected_signals: list) -> float:
    if not expected_signals:
        return 0.0
    output_lower = output.lower()
    hits = sum(1 for s in expected_signals if s.lower() in output_lower)
    return hits / len(expected_signals)


def llm_judge(client, input_text: str, output: str) -> float:
    prompt = f"""You are evaluating prompt-engineering advice. Rate quality (1-10).

User asked:
{input_text[:500]}

Response:
{output[:2000]}

Rate ONLY on these criteria (equal weight):
1. Actionability: Does it provide a concrete, usable prompt or fix (not just theory)?
2. Structure: Does the advice use proper prompt techniques (output format, role, numbered rules, edge cases)?
3. Specificity: Does it name specific techniques (few-shot, grounding, schema) rather than vague suggestions?
4. Correctness: Is the prompt-engineering advice technically sound?

A short, structured, actionable response with a concrete prompt is BETTER than a long verbose one.
Reply with one number 1-10. No explanation."""

    try:
        r = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=JUDGE_MAX_TOKENS,
            temperature=0,
        )
        text = (r.choices[0].message.content or "").strip()
        numbers = re.findall(r"[0-9]+(?:\.[0-9]+)?", text)
        if numbers:
            score = float(numbers[0])
            return min(10.0, max(1.0, score)) / 10.0
    except Exception:
        pass
    return 0.0


def main():
    if not RESULTS_PATH.exists():
        print(f"Run runner.py first. Missing {RESULTS_PATH}", file=sys.stderr)
        sys.exit(1)

    results = json.loads(RESULTS_PATH.read_text())
    client = get_client()

    scored = []
    for i, row in enumerate(results):
        case_id = row["id"]
        inp = row["input"]
        signals = row.get("expected_signals", [])
        out_without = row.get("output_without_skill", "")
        out_with = row.get("output_with_skill", "")

        # Rule-based scoring checks required signals; the judge score is a
        # secondary quality proxy and should not replace deterministic checks.
        rb_without = rule_based_score(out_without, signals)
        rb_with = rule_based_score(out_with, signals)

        print(f"  [{case_id}] rule-based...", flush=True)
        print(f"  [{case_id}] LLM judge (without)...", flush=True)
        lj_without = llm_judge(client, inp, out_without)
        print(f"  [{case_id}] LLM judge (with)...", flush=True)
        lj_with = llm_judge(client, inp, out_with)

        scored.append({
            "id": case_id,
            "category": row.get("category", "unknown"),
            "input": inp[:200],
            "rule_based": {"without": rb_without, "with": rb_with},
            "llm_judge": {"without": lj_without, "with": lj_with},
        })

    SCORES_PATH.write_text(json.dumps(scored, indent=2))
    print(f"Wrote scores for {len(scored)} cases to {SCORES_PATH}")


if __name__ == "__main__":
    main()
