#!/usr/bin/env python3
"""
Lint and validate every skill package under skills/.

Enforces the Adaline skill contract and the Agent Skills specification
(https://agentskills.io/specification):

  Structural   — SKILL.md present, references/ dir with ≥1 file, body ≥100 chars
  Frontmatter  — valid YAML, required name + description fields
  Naming       — kebab-case, ≤64 chars, no consecutive/trailing hyphens, matches dir
  Description  — 10-500 characters
  Authoring    — no markdown [text](url) links in body
"""

from __future__ import annotations

import pathlib
import re
import sys
from dataclasses import dataclass, field

try:
    import yaml
except ImportError:  # pragma: no cover - fallback keeps validation usable in clean shells.
    yaml = None

ROOT = pathlib.Path(__file__).resolve().parent.parent
SKILLS_ROOT = ROOT / "skills"

KEBAB_RE = re.compile(r"^[a-z][a-z0-9-]*$")
DOUBLE_HYPHEN_RE = re.compile(r"--")
MD_LINK_RE = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")
STALE_PATTERNS = [
    (re.compile(r"https://api\.adaline\.ai/v1\b"), "uses old v1 API host"),
    (re.compile(r"\bx-api-key\b"), "uses old x-api-key auth header"),
    (re.compile(r"\bpageSize\b|\bpage=1\b"), "uses old page/pageSize pagination"),
    (re.compile(r"/prompts/\{promptId\}/versions\b"), "mentions removed prompt versions endpoint"),
    (re.compile(r"\bevaluatorIds\b"), "uses old plural evaluatorIds field"),
    (re.compile(r"\browIds\b"), "uses old dynamic-column rowIds field"),
    (re.compile(r"\bdynamic-function\b"), "mentions removed dynamic-function column type"),
    (re.compile(r"POST\s+/v2/deployments\b|POST\s+\|\s+/v2/deployments\b"), "mentions unsupported public create-deployment API"),
    (re.compile(r"\bmonitor\.logSpan\("), "mentions removed top-level monitor.logSpan call"),
    (re.compile(r"\bmonitor\.log_span\("), "mentions removed top-level monitor.log_span call"),
    (re.compile(r"\btrace\.end\(status="), "uses old Python trace.end(status=...) form"),
    (re.compile(r"\bspan\.end\(status="), "uses old Python span.end(status=...) form"),
]

NAME_MAX = 64
DESC_MIN = 10
DESC_MAX = 500
BODY_MIN = 100


# ── Data ─────────────────────────────────────────────────────────────────────


@dataclass
class Diagnostic:
    """One problem found in a skill."""
    skill: str
    message: str

    def __str__(self) -> str:
        return f"  {self.skill}: {self.message}"


@dataclass
class SkillPackage:
    """Represents a single skill directory to validate."""
    path: pathlib.Path

    @property
    def dir_name(self) -> str:
        return self.path.name

    @property
    def skill_md(self) -> pathlib.Path:
        return self.path / "SKILL.md"

    @property
    def refs_dir(self) -> pathlib.Path:
        return self.path / "references"


@dataclass
class LintReport:
    """Collects diagnostics across all skills."""
    diagnostics: list[Diagnostic] = field(default_factory=list)
    checked: int = 0

    def add(self, skill: str, msg: str) -> None:
        self.diagnostics.append(Diagnostic(skill, msg))

    @property
    def ok(self) -> bool:
        return len(self.diagnostics) == 0


# ── Frontmatter parsing ─────────────────────────────────────────────────────


def extract_frontmatter(text: str) -> tuple[dict | None, str, str | None]:
    """
    Split SKILL.md into (frontmatter_dict, body_text, error).
    Returns (None, "", error) on parse failure.
    """
    if not text.startswith("---"):
        return None, "", "SKILL.md must start with '---' (YAML frontmatter)"

    closing = text.find("\n---", 3)
    if closing == -1:
        return None, "", "SKILL.md frontmatter missing closing '---'"

    raw_yaml = text[3:closing].strip()
    body = text[closing + 4:].strip()

    if yaml is not None:
        try:
            parsed = yaml.safe_load(raw_yaml)
        except yaml.YAMLError as exc:
            return None, body, f"frontmatter YAML is invalid: {exc}"
    else:
        parsed = {}
        for line in raw_yaml.splitlines():
            if not line.strip():
                continue
            if ":" not in line:
                return None, body, f"frontmatter line is invalid without PyYAML: {line!r}"
            key, value = line.split(":", 1)
            value = value.strip()
            if len(value) >= 2 and value[0] == value[-1] and value[0] in {"'", '"'}:
                value = value[1:-1]
            parsed[key.strip()] = value

    if not isinstance(parsed, dict):
        return None, body, "frontmatter must be a YAML mapping (key: value pairs)"

    return parsed, body, None


# ── Checks ───────────────────────────────────────────────────────────────────


def check_structure(pkg: SkillPackage, report: LintReport) -> None:
    """Verify SKILL.md exists and references/ has content."""
    if not pkg.skill_md.is_file():
        report.add(pkg.dir_name, "missing SKILL.md")
        return

    if not pkg.refs_dir.is_dir():
        report.add(pkg.dir_name, "missing references/ directory")
    else:
        ref_files = [f for f in pkg.refs_dir.iterdir() if f.is_file() and not f.name.startswith(".")]
        if not ref_files:
            report.add(pkg.dir_name, "references/ is empty — need at least one reference file")


def check_frontmatter(pkg: SkillPackage, report: LintReport) -> tuple[dict | None, str]:
    """Parse and validate frontmatter fields. Returns (data, body) for downstream checks."""
    text = pkg.skill_md.read_text(encoding="utf-8")
    data, body, err = extract_frontmatter(text)

    if err:
        report.add(pkg.dir_name, err)
        return None, ""

    for key in ("name", "description"):
        val = data.get(key)
        if val is None:
            report.add(pkg.dir_name, f"frontmatter missing required field '{key}'")
        elif not isinstance(val, str) or not val.strip():
            report.add(pkg.dir_name, f"frontmatter field '{key}' must be a non-empty string")

    return data, body


def check_naming(pkg: SkillPackage, data: dict, report: LintReport) -> None:
    """Validate name field against kebab-case rules and Agent Skills spec."""
    name = data["name"].strip()

    if not KEBAB_RE.match(name):
        report.add(pkg.dir_name, f"name must be kebab-case — got '{name}'")

    if name != pkg.dir_name:
        report.add(pkg.dir_name, f"name '{name}' does not match directory '{pkg.dir_name}'")

    if len(name) > NAME_MAX:
        report.add(pkg.dir_name, f"name is {len(name)} chars (max {NAME_MAX})")

    if DOUBLE_HYPHEN_RE.search(name):
        report.add(pkg.dir_name, "name contains consecutive hyphens")

    if name.endswith("-"):
        report.add(pkg.dir_name, "name ends with a hyphen")


def check_description(pkg: SkillPackage, data: dict, report: LintReport) -> None:
    """Validate description length."""
    desc = data["description"].strip()
    length = len(desc)

    if length < DESC_MIN:
        report.add(pkg.dir_name, f"description too short ({length} chars, min {DESC_MIN})")

    if length > DESC_MAX:
        report.add(pkg.dir_name, f"description too long ({length} chars, max {DESC_MAX})")


def check_body(pkg: SkillPackage, body: str, report: LintReport) -> None:
    """Validate SKILL.md body content and authoring rules."""
    if len(body) < BODY_MIN:
        report.add(pkg.dir_name, f"SKILL.md body too short ({len(body)} chars, min {BODY_MIN})")

    links = MD_LINK_RE.findall(body)
    if links:
        samples = ", ".join(f"[{t}]({u})" for t, u in links[:3])
        report.add(
            pkg.dir_name,
            f"SKILL.md contains {len(links)} markdown link(s): {samples} "
            f"— use plain text instead"
        )


def check_stale_contract_patterns(pkg: SkillPackage, report: LintReport) -> None:
    """Catch high-risk stale Adaline API/SDK patterns in skill and reference docs."""
    files = [pkg.skill_md]
    if pkg.refs_dir.is_dir():
        files.extend(sorted(f for f in pkg.refs_dir.iterdir() if f.is_file() and not f.name.startswith(".")))

    for path in files:
        text = path.read_text(encoding="utf-8")
        rel = path.relative_to(ROOT)
        for pattern, message in STALE_PATTERNS:
            match = pattern.search(text)
            if match:
                line = text[: match.start()].count("\n") + 1
                report.add(pkg.dir_name, f"{rel}:{line}: {message}")


# ── Orchestration ────────────────────────────────────────────────────────────


def lint_skill(pkg: SkillPackage, report: LintReport) -> None:
    """Run all checks on a single skill package."""
    report.checked += 1

    check_structure(pkg, report)
    if not pkg.skill_md.is_file():
        return

    data, body = check_frontmatter(pkg, report)
    if data is None or "name" not in data or "description" not in data:
        return

    check_naming(pkg, data, report)
    check_description(pkg, data, report)
    check_body(pkg, body, report)
    check_stale_contract_patterns(pkg, report)


def discover_skills() -> list[SkillPackage]:
    """Find all skill directories under skills/."""
    if not SKILLS_ROOT.is_dir():
        sys.exit(f"skills/ directory not found at {SKILLS_ROOT}")

    return sorted(
        [SkillPackage(p) for p in SKILLS_ROOT.iterdir() if p.is_dir() and not p.name.startswith(".")],
        key=lambda s: s.dir_name,
    )


def print_report(report: LintReport) -> None:
    """Print results grouped by skill."""
    skills_with_errors = {d.skill for d in report.diagnostics}

    for pkg in discover_skills():
        if pkg.dir_name in skills_with_errors:
            print(f"  FAIL  skills/{pkg.dir_name}")
            for d in report.diagnostics:
                if d.skill == pkg.dir_name:
                    print(f"          {d.message}")
        else:
            print(f"  ok    skills/{pkg.dir_name}")

    print()
    if report.ok:
        print(f"All {report.checked} skill(s) passed.")
    else:
        print(f"{len(report.diagnostics)} problem(s) in {len(skills_with_errors)} skill(s).")


def main() -> int:
    skills = discover_skills()
    if not skills:
        print("No skill directories found under skills/.")
        return 0

    report = LintReport()
    for pkg in skills:
        lint_skill(pkg, report)

    print_report(report)
    return 0 if report.ok else 1


if __name__ == "__main__":
    sys.exit(main())
