#!/usr/bin/env python3
"""Score outputs: rule-based + LLM-as-judge. Reads results.json, writes scores.json."""
import json, os, re, sys
from pathlib import Path

try:
    from openai import OpenAI
except ImportError:
    print("Install openai: pip install openai", file=sys.stderr); sys.exit(1)

EVALS_DIR = Path(__file__).resolve().parent
RESULTS_PATH = EVALS_DIR / "results.json"
SCORES_PATH = EVALS_DIR / "scores.json"
MODEL = os.environ.get("EVAL_MODEL", "gpt-4o-mini")

def get_client():
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key: print("Set OPENAI_API_KEY", file=sys.stderr); sys.exit(1)
    base_url = os.environ.get("OPENAI_API_BASE")
    return OpenAI(api_key=api_key, base_url=base_url.rstrip("/") if base_url else None)

def rule_based_score(output, signals):
    if not signals: return 0.0
    lower = output.lower()
    return sum(1 for s in signals if s.lower() in lower) / len(signals)

def llm_judge(client, inp, output):
    prompt = f"""You are evaluating prompt deployment advice. Rate quality (1-10).

User asked: {inp[:500]}

Response: {output[:2000]}

Rate ONLY on:
1. Actionability: Does it provide concrete configs, deployment plans, or rollback procedures?
2. Structure: Does it use proper deployment techniques (versioning, canary, A/B testing, feature flags)?
3. Specificity: Does it name specific patterns (semantic versioning, traffic split, registry) vs vague advice?
4. Correctness: Is the deployment guidance technically sound and production-ready?

A structured response with copy-paste configs or deployment plans is BETTER than generic advice.
Reply with one number 1-10. No explanation."""
    try:
        r = client.chat.completions.create(model=MODEL, messages=[{"role":"user","content":prompt}], max_tokens=16, temperature=0)
        nums = re.findall(r"[0-9]+(?:\.[0-9]+)?", (r.choices[0].message.content or "").strip())
        if nums: return min(10.0, max(1.0, float(nums[0]))) / 10.0
    except Exception: pass
    return 0.0

def main():
    if not RESULTS_PATH.exists(): print(f"Run runner.py first.", file=sys.stderr); sys.exit(1)
    results = json.loads(RESULTS_PATH.read_text())
    client = get_client()
    scored = []
    for row in results:
        cid = row["id"]
        # Rule-based scoring checks required signals; the judge score is a
        # secondary quality proxy and should not replace deterministic checks.
        rb_w = rule_based_score(row["output_without_skill"], row.get("expected_signals",[]))
        rb_s = rule_based_score(row["output_with_skill"], row.get("expected_signals",[]))
        print(f"  [{cid}] scoring...", flush=True)
        lj_w = llm_judge(client, row["input"], row["output_without_skill"])
        lj_s = llm_judge(client, row["input"], row["output_with_skill"])
        scored.append({"id": cid, "category": row.get("category",""), "input": row["input"][:200],
                        "rule_based": {"without": rb_w, "with": rb_s},
                        "llm_judge": {"without": lj_w, "with": lj_s}})
    SCORES_PATH.write_text(json.dumps(scored, indent=2))
    print(f"Wrote scores for {len(scored)} cases to {SCORES_PATH}")

if __name__ == "__main__": main()
