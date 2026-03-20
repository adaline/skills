#!/usr/bin/env python3
"""
Run each test case: once without the skill, once with SKILL.md as system context.
Outputs written to results.json for scoring and reporting.
"""
import json
import os
import sys
from pathlib import Path

try:
    from openai import OpenAI
except ImportError:
    print("Install openai: pip install openai", file=sys.stderr)
    sys.exit(1)

EVALS_DIR = Path(__file__).resolve().parent
SKILL_PATH = EVALS_DIR.parent.parent / "prompt-engineering" / "SKILL.md"
TEST_CASES_PATH = EVALS_DIR / "test_cases.json"
RESULTS_PATH = EVALS_DIR / "results.json"

MODEL = os.environ.get("EVAL_MODEL", "gpt-4o-mini")
MAX_TOKENS = 1024


def get_client():
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        print("Set OPENAI_API_KEY", file=sys.stderr)
        sys.exit(1)
    base_url = os.environ.get("OPENAI_API_BASE")
    return OpenAI(api_key=api_key, base_url=base_url.rstrip("/") if base_url else None)


def load_skill():
    if not SKILL_PATH.exists():
        print(f"Skill not found: {SKILL_PATH}", file=sys.stderr)
        sys.exit(1)
    return SKILL_PATH.read_text()


def load_cases():
    data = json.loads(TEST_CASES_PATH.read_text())
    return data if isinstance(data, list) else data.get("cases", data)


def run_one(client, user_message: str, system_message: str | None) -> str:
    messages = []
    if system_message:
        messages.append({"role": "system", "content": system_message})
    messages.append({"role": "user", "content": user_message})
    r = client.chat.completions.create(
        model=MODEL,
        messages=messages,
        max_tokens=MAX_TOKENS,
        temperature=0.3,
    )
    return (r.choices[0].message.content or "").strip()


def main():
    client = get_client()
    skill_text = load_skill()
    cases = load_cases()

    results = []
    for i, tc in enumerate(cases):
        case_id = tc.get("id", f"case_{i}")
        user_input = tc.get("input", tc.get("user_input", ""))
        if not user_input:
            continue
        # This harness measures only one variable: whether SKILL.md is injected
        # as system context. Keep the user input identical across both runs.
        print(f"  [{case_id}] without skill...", flush=True)
        out_without = run_one(client, user_input, None)
        print(f"  [{case_id}] with skill...", flush=True)
        out_with = run_one(client, user_input, skill_text)
        results.append({
            "id": case_id,
            "category": tc.get("category", "unknown"),
            "input": user_input,
            "expected_signals": tc.get("expected_signals", []),
            "output_without_skill": out_without,
            "output_with_skill": out_with,
        })

    RESULTS_PATH.write_text(json.dumps(results, indent=2))
    print(f"Wrote {len(results)} results to {RESULTS_PATH}")


if __name__ == "__main__":
    main()
