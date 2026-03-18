#!/usr/bin/env python3
"""Read scores.json and print evaluation report."""
import json
from pathlib import Path

EVALS_DIR = Path(__file__).resolve().parent
SCORES_PATH = EVALS_DIR / "scores.json"

def main():
    if not SCORES_PATH.exists(): raise SystemExit(f"Run scoring.py first. Missing {SCORES_PATH}")
    scores = json.loads(SCORES_PATH.read_text())
    print("=" * 60)
    print(f"{EVALS_DIR.name.upper()} SKILL EVAL REPORT")
    print("=" * 60)
    print("\n--- Per-case (rule-based score 0-1) ---\n")
    for s in scores:
        w, ws = s["rule_based"]["without"], s["rule_based"]["with"]
        d = ws - w
        print(f"  {s['id']} [{s['category']}]")
        print(f"    input: {s['input'][:70]}...")
        print(f"    without: {w:.2f}  with: {ws:.2f}  delta: {d:+.2f}\n")
    avg_w = sum(s["rule_based"]["without"] for s in scores) / len(scores)
    avg_s = sum(s["rule_based"]["with"] for s in scores) / len(scores)
    print("--- Summary (rule-based) ---")
    print(f"  Average without skill: {avg_w:.2f}")
    print(f"  Average with skill:   {avg_s:.2f}")
    print(f"  Overall improvement:   {avg_s - avg_w:+.2f}\n")
    if any(s.get("llm_judge") for s in scores):
        lj_w = sum(s["llm_judge"]["without"] for s in scores) / len(scores)
        lj_s = sum(s["llm_judge"]["with"] for s in scores) / len(scores)
        print("--- Summary (LLM-as-judge, 0-1) ---")
        print(f"  Average without skill: {lj_w:.2f}")
        print(f"  Average with skill:   {lj_s:.2f}")
        print(f"  Overall improvement:   {lj_s - lj_w:+.2f}\n")
    by_with = sorted(scores, key=lambda x: x["rule_based"]["with"])
    print("--- Worst-performing cases ---")
    for s in by_with[:5]: print(f"  {s['id']} ({s['category']}): {s['rule_based']['with']:.2f}")
    print()
    no_imp = [s for s in scores if s["rule_based"]["with"] <= s["rule_based"]["without"]]
    print("--- No or negative improvement (delta <= 0) ---")
    for s in no_imp: print(f"  {s['id']}: delta {s['rule_based']['with'] - s['rule_based']['without']:+.2f}")
    if not no_imp: print("  (none)")
    print("\n" + "=" * 60)

if __name__ == "__main__": main()
