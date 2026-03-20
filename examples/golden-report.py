#!/usr/bin/env python3
"""Generalized from evals/*/report.py."""

import json
from pathlib import Path

EVALS_DIR = Path(__file__).resolve().parent
SCORES_PATH = EVALS_DIR / "scores.json"


def main() -> None:
    scores = json.loads(SCORES_PATH.read_text())
    avg_without = sum(row["rule_based"]["without"] for row in scores) / len(scores)
    avg_with = sum(row["rule_based"]["with"] for row in scores) / len(scores)

    print("Average without skill:", round(avg_without, 2))
    print("Average with skill:", round(avg_with, 2))
    print("Delta:", round(avg_with - avg_without, 2))
