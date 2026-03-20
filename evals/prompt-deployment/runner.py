#!/usr/bin/env python3
"""Run each test case with and without the skill. Writes results.json."""
import json, os, sys
from pathlib import Path

try:
    from openai import OpenAI
except ImportError:
    print("Install openai: pip install openai", file=sys.stderr); sys.exit(1)

EVALS_DIR = Path(__file__).resolve().parent
SKILL_NAME = EVALS_DIR.name
SKILL_PATH = EVALS_DIR.parent.parent / SKILL_NAME / "SKILL.md"
TEST_CASES_PATH = EVALS_DIR / "test_cases.json"
RESULTS_PATH = EVALS_DIR / "results.json"
MODEL = os.environ.get("EVAL_MODEL", "gpt-4o-mini")

def get_client():
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key: print("Set OPENAI_API_KEY", file=sys.stderr); sys.exit(1)
    base_url = os.environ.get("OPENAI_API_BASE")
    return OpenAI(api_key=api_key, base_url=base_url.rstrip("/") if base_url else None)

def run_one(client, user_msg, system_msg=None):
    msgs = []
    if system_msg: msgs.append({"role": "system", "content": system_msg})
    msgs.append({"role": "user", "content": user_msg})
    r = client.chat.completions.create(model=MODEL, messages=msgs, max_tokens=1024, temperature=0.3)
    return (r.choices[0].message.content or "").strip()

def main():
    client = get_client()
    skill = SKILL_PATH.read_text()
    cases = json.loads(TEST_CASES_PATH.read_text())
    results = []
    for tc in cases:
        cid = tc["id"]
        inp = tc["input"]
        # This harness measures only one variable: whether SKILL.md is injected
        # as system context. Keep the user input identical across both runs.
        print(f"  [{cid}] without skill...", flush=True)
        out_without = run_one(client, inp)
        print(f"  [{cid}] with skill...", flush=True)
        out_with = run_one(client, inp, skill)
        results.append({"id": cid, "category": tc.get("category",""), "input": inp,
                         "expected_signals": tc.get("expected_signals",[]),
                         "output_without_skill": out_without, "output_with_skill": out_with})
    RESULTS_PATH.write_text(json.dumps(results, indent=2))
    print(f"Wrote {len(results)} results to {RESULTS_PATH}")

if __name__ == "__main__": main()
