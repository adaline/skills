#!/usr/bin/env python3
"""Generalized from the per-skill eval runners in evals/*/runner.py."""

import json
import os
import sys
from pathlib import Path

from openai import OpenAI

EVALS_DIR = Path(__file__).resolve().parent
SKILL_NAME = EVALS_DIR.name
SKILL_PATH = EVALS_DIR.parent.parent / SKILL_NAME / "SKILL.md"
TEST_CASES_PATH = EVALS_DIR / "test_cases.json"
RESULTS_PATH = EVALS_DIR / "results.json"


def get_client() -> OpenAI:
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        print("Set OPENAI_API_KEY", file=sys.stderr)
        sys.exit(1)
    return OpenAI(api_key=api_key)


def main() -> None:
    client = get_client()
    skill_text = SKILL_PATH.read_text()
    cases = json.loads(TEST_CASES_PATH.read_text())
    results = []

    for case in cases:
        user_input = case["input"]

        # Keep the user input constant. System prompt injection is the only
        # independent variable this harness is trying to measure.
        baseline = run_one(client, user_input, None)
        with_skill = run_one(client, user_input, skill_text)

        results.append(
            {
                "id": case["id"],
                "category": case.get("category", ""),
                "input": user_input,
                "expected_signals": case.get("expected_signals", []),
                "output_without_skill": baseline,
                "output_with_skill": with_skill,
            }
        )

    RESULTS_PATH.write_text(json.dumps(results, indent=2))
