#!/usr/bin/env python3
"""Generalized from the per-skill eval scorers in evals/*/scoring.py."""

import json
from pathlib import Path

EVALS_DIR = Path(__file__).resolve().parent
RESULTS_PATH = EVALS_DIR / "results.json"
SCORES_PATH = EVALS_DIR / "scores.json"


def rule_based_score(output: str, expected_signals: list[str]) -> float:
    if not expected_signals:
        return 0.0
    lower = output.lower()
    hits = sum(1 for signal in expected_signals if signal.lower() in lower)
    return hits / len(expected_signals)


def main() -> None:
    rows = json.loads(RESULTS_PATH.read_text())
    scored = []

    for row in rows:
        scored.append(
            {
                "id": row["id"],
                "rule_based": {
                    "without": rule_based_score(row["output_without_skill"], row["expected_signals"]),
                    "with": rule_based_score(row["output_with_skill"], row["expected_signals"]),
                },
            }
        )

    SCORES_PATH.write_text(json.dumps(scored, indent=2))
