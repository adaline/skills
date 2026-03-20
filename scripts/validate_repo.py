#!/usr/bin/env python3
"""Validate public repo structure and skill quality guardrails."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
REQUIRED_REPO_FILES = [
    "README.md",
    "LICENSE",
    "CONTRIBUTING.md",
    "CODE_OF_CONDUCT.md",
    "SECURITY.md",
    "SUPPORT.md",
    ".github/workflows/validate-repo.yml",
]
REQUIRED_SKILL_SECTIONS = [
    "## Instant Fixes",
    "## Decision Engine",
]
REQUIRED_REFERENCE_FILES = [
    "references/patterns.md",
    "references/review-checklist.md",
]
REQUIRED_EVAL_FILES = [
    "run_all.py",
    "runner.py",
    "scoring.py",
    "report.py",
    "test_cases.json",
]


def fail(errors: list[str]) -> int:
    for err in errors:
        print(f"[FAIL] {err}")
    return 1


def parse_frontmatter(text: str) -> tuple[str | None, str | None]:
    match = re.match(r"^---\n(.*?)\n---\n", text, re.DOTALL)
    if not match:
        return None, None

    frontmatter = match.group(1).splitlines()
    name = None
    description_lines: list[str] = []
    in_description = False

    for line in frontmatter:
        stripped = line.strip()
        if stripped.startswith("name:"):
            name = stripped.split(":", 1)[1].strip().strip('"')
            in_description = False
        elif stripped.startswith("description:"):
            remainder = stripped.split(":", 1)[1].strip()
            in_description = True
            if remainder and remainder not in {">-", "|", ">"}:
                description_lines.append(remainder.strip('"'))
        elif in_description and (line.startswith("  ") or line.startswith("\t")):
            description_lines.append(stripped.strip('"'))
        else:
            in_description = False

    description = " ".join(description_lines).strip() if description_lines else None
    return name, description


def main() -> int:
    errors: list[str] = []

    for rel in REQUIRED_REPO_FILES:
        if not (ROOT / rel).exists():
            errors.append(f"Missing required repo file: {rel}")

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    skill_dirs = sorted(
        path.parent
        for path in ROOT.glob("*/SKILL.md")
        if path.parent.name not in {"template", "skills"}
    )

    if not skill_dirs:
        errors.append("No root-level skills found.")

    for skill_dir in skill_dirs:
        skill_name = skill_dir.name
        skill_path = skill_dir / "SKILL.md"
        skill_text = skill_path.read_text(encoding="utf-8")
        name, description = parse_frontmatter(skill_text)

        if name != skill_name:
            errors.append(f"{skill_path}: frontmatter name must match directory name ({skill_name})")
        if not description:
            errors.append(f"{skill_path}: missing description in frontmatter")
        else:
            if len(description) > 1024:
                errors.append(f"{skill_path}: description exceeds 1024 characters")
            if "Use when" not in description:
                errors.append(f"{skill_path}: description should include 'Use when' activation guidance")
            if "Does NOT cover" not in description:
                errors.append(f"{skill_path}: description should include explicit exclusions via 'Does NOT cover'")

        for section in REQUIRED_SKILL_SECTIONS:
            if section not in skill_text:
                errors.append(f"{skill_path}: missing required section '{section}'")

        for rel in REQUIRED_REFERENCE_FILES:
            if not (skill_dir / rel).exists():
                errors.append(f"{skill_dir}: missing {rel}")

        eval_dir = ROOT / "evals" / skill_name
        if not eval_dir.exists():
            errors.append(f"Missing eval directory for {skill_name}: {eval_dir}")
        else:
            for rel in REQUIRED_EVAL_FILES:
                if not (eval_dir / rel).exists():
                    errors.append(f"{eval_dir}: missing {rel}")

            test_cases_path = eval_dir / "test_cases.json"
            try:
                test_cases = json.loads(test_cases_path.read_text(encoding="utf-8"))
            except Exception as exc:  # noqa: BLE001
                errors.append(f"{test_cases_path}: invalid JSON ({exc})")
            else:
                if len(test_cases) < 10:
                    errors.append(f"{test_cases_path}: expected at least 10 test cases")
                ids = [case.get("id") for case in test_cases]
                if len(ids) != len(set(ids)):
                    errors.append(f"{test_cases_path}: duplicate test case ids found")

        if skill_name not in readme:
            errors.append(f"README.md does not mention skill '{skill_name}'")

    if errors:
        return fail(errors)

    print(f"[OK] Validated {len(skill_dirs)} skills and repo structure.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
