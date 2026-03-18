#!/usr/bin/env python3
"""
Read scores.json and print report: per-case deltas, averages, worst cases,
no-improvement cases, and improvement suggestions for the skill.
"""
import json
from pathlib import Path

EVALS_DIR = Path(__file__).resolve().parent
SCORES_PATH = EVALS_DIR / "scores.json"
RESULTS_PATH = EVALS_DIR / "results.json"


def load_scores():
    if not SCORES_PATH.exists():
        raise SystemExit(f"Run scoring.py first. Missing {SCORES_PATH}")
    return json.loads(SCORES_PATH.read_text())


def load_results():
    if not RESULTS_PATH.exists():
        return []
    return json.loads(RESULTS_PATH.read_text())


def main():
    scores = load_scores()
    results = load_results()
    results_by_id = {r["id"]: r for r in results}

    metric = "rule_based"
    print("=" * 60)
    print("PROMPT-ENGINEERING SKILL EVAL REPORT")
    print("=" * 60)
    print()

    print("--- Per-case (rule-based score 0-1) ---")
    print()
    for s in scores:
        w = s["rule_based"]["without"]
        wj = s["rule_based"]["with"]
        delta = wj - w
        delta_str = f"+{delta:.2f}" if delta >= 0 else f"{delta:.2f}"
        print(f"  {s['id']} [{s['category']}]")
        print(f"    input: {s['input'][:70]}...")
        print(f"    without: {w:.2f}  with: {wj:.2f}  delta: {delta_str}")
        print()

    avg_without = sum(s["rule_based"]["without"] for s in scores) / len(scores)
    avg_with = sum(s["rule_based"]["with"] for s in scores) / len(scores)
    avg_delta = avg_with - avg_without

    print("--- Summary (rule-based) ---")
    print(f"  Average without skill: {avg_without:.2f}")
    print(f"  Average with skill:   {avg_with:.2f}")
    print(f"  Overall improvement:   {avg_delta:+.2f}")
    print()

    if any(s.get("llm_judge") for s in scores):
        lj_without = sum(s["llm_judge"]["without"] for s in scores) / len(scores)
        lj_with = sum(s["llm_judge"]["with"] for s in scores) / len(scores)
        print("--- Summary (LLM-as-judge, 0-1) ---")
        print(f"  Average without skill: {lj_without:.2f}")
        print(f"  Average with skill:   {lj_with:.2f}")
        print(f"  Overall improvement:   {lj_with - lj_without:+.2f}")
        print()

    print("--- Worst-performing cases (lowest score WITH skill) ---")
    by_with = sorted(scores, key=lambda x: x["rule_based"]["with"])
    for s in by_with[:5]:
        print(f"  {s['id']} ({s['category']}): {s['rule_based']['with']:.2f}")
    print()

    print("--- No or negative improvement (delta <= 0) ---")
    no_improve = [s for s in scores if s["rule_based"]["with"] <= s["rule_based"]["without"]]
    for s in no_improve:
        d = s["rule_based"]["with"] - s["rule_based"]["without"]
        print(f"  {s['id']} ({s['category']}): delta {d:+.2f}")
    if not no_improve:
        print("  (none)")
    print()

    print("--- Possible reasons (heuristics) ---")
    if not no_improve:
        print("  (N/A — no cases with delta <= 0)")
    for s in no_improve:
        cat = s["category"]
        if "hallucination" in cat:
            print(f"  {s['id']}: Hallucination-fixing cases may need stronger grounding wording in skill.")
        elif "few_shot" in cat:
            print(f"  {s['id']}: Few-shot advice may be buried in skill; model might not surface it first.")
        elif "structured_output" in cat:
            print(f"  {s['id']}: Structured-output may need more prominent schema examples.")
        else:
            print(f"  {s['id']}: Check if expected_signals match skill wording; or case is ambiguous.")
    if no_improve and len(no_improve) <= 3:
        print("  Consider: run 2–3 times to see if variance; or add clearer expected_signals.")
    print()

    print("--- Suggested SKILL.md improvements (do not apply automatically) ---")
    suggestions = []
    if no_improve:
        cats = set(s["category"] for s in no_improve)
        if "hallucination_fixing" in cats:
            suggestions.append("Add a dedicated 'Grounding' subsection with copy-paste phrasing for RAG/context-only answers.")
        if "few_shot" in cats:
            suggestions.append("Move few-shot rules higher (e.g. right after Instant Fixes) and add a minimal 3-line template.")
        if "structured_output" in cats:
            suggestions.append("Add a 'Force JSON' checklist: Return JSON, schema block, 'No markdown or prose'.")
    if avg_delta < 0.1 and avg_delta >= 0:
        suggestions.append("Improvement is small; consider strengthening anti-patterns and adding 1–2 more instant-fix examples.")
    worst_cats = [s["category"] for s in by_with[:5]]
    if "prompt_debugging" in worst_cats:
        suggestions.append("Prompt-debugging: add a short 'Diagnose then fix' flow (symptom → table → fix) near the top.")
    for line in suggestions or ["No automatic suggestions; review worst and no-improvement cases above."]:
        print(f"  - {line}")
    print()
    print("=" * 60)


if __name__ == "__main__":
    main()
