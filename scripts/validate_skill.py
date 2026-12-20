#!/usr/bin/env python3
"""Deterministic, zero-dependency validator for the procurement-pilot Agent Skill.

Checks:
  1. Required files exist (SKILL.md, output.schema.json, sample-output.json, eval_cases.json).
  2. YAML frontmatter in SKILL.md contains name & description and stays within lean budget.
  3. All mandatory governance sections exist in SKILL.md.
  4. Every relative markdown link inside SKILL.md resolves to a real file.
  5. Keyless invariant: no mandatory API keys / env secrets required in SKILL.md or references.
  6. output.schema.json declares required governance fields and sample-output.json satisfies them.
  7. eval_cases.json covers all 4 mandatory eval types.

Exit codes:
  0 = PASS
  1 = Validation failure
  2 = CLI / file usage error
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

REQUIRED_SECTIONS = [
    "Keyless Invariant",
    "Assumptions & Boundaries",
    "Known Failure Modes",
    "Escalation Triggers",
    "Confidence Definition",
    "Human-in-the-Loop Protocol",
]

REQUIRED_SCHEMA_FIELDS = [
    "confidence_level",
    "dimension_confidence",
    "assumptions",
    "data_gaps",
    "risk_flags",
    "fair_price_band",
    "shortlisted",
    "eliminated",
]

REQUIRED_EVAL_TYPES = {
    "happy_path",
    "underspecified",
    "edge_trap",
    "adversarial_failure",
}

MAX_SKILL_BYTES = 18000
FORBIDDEN_KEY_PATTERN = re.compile(
    r"(export\s+[A-Z0-9_]*API_KEY=|OPENAI_API_KEY|ANTHROPIC_API_KEY|BRAVE_API_KEY|TAVILY_API_KEY|SERPER_API_KEY|NEOXLINK_API_KEY)",
    re.IGNORECASE,
)
MD_LINK_PATTERN = re.compile(r"\[[^\]]+\]\(([^)]+)\)")


def check_frontmatter(text: str) -> tuple[bool, str]:
    if not text.startswith("---\n"):
        return False, "Missing opening YAML frontmatter delimiter"
    parts = text.split("---\n", 2)
    if len(parts) < 3:
        return False, "Missing closing YAML frontmatter delimiter"
    fm = parts[1]
    if "name:" not in fm or "description:" not in fm:
        return False, "Frontmatter must include 'name:' and 'description:'"
    return True, "YAML frontmatter valid"


def check_relative_links(skill_md: Path, text: str) -> tuple[list[str], list[str]]:
    ok_links: list[str] = []
    broken: list[str] = []
    for match in MD_LINK_PATTERN.finditer(text):
        target = match.group(1).strip()
        if target.startswith(("http://", "https://", "#", "mailto:")):
            continue
        clean = target.split("#", 1)[0]
        if not clean:
            continue
        resolved = (skill_md.parent / clean).resolve()
        if resolved.exists():
            ok_links.append(clean)
        else:
            broken.append(clean)
    return ok_links, broken


def validate_sample_against_required(sample: dict, schema: dict) -> list[str]:
    errors: list[str] = []
    for key in schema.get("required", []):
        if key not in sample:
            errors.append(f"sample-output.json missing required key: {key}")

    weights = sample.get("weights", {})
    if isinstance(weights, dict):
        total = sum(float(v) for v in weights.values())
        if abs(total - 100.0) > 1e-6:
            errors.append(f"sample-output.json weights must sum to 100 (got {total})")

    dim = sample.get("dimension_confidence", {})
    valid_levels = {"low", "medium", "high"}
    rank = {"low": 0, "medium": 1, "high": 2}
    if isinstance(dim, dict) and dim:
        if not all(v in valid_levels for v in dim.values()):
            errors.append("dimension_confidence values must be low/medium/high")
        else:
            expected_min = min(dim.values(), key=lambda x: rank[x])
            if sample.get("confidence_level") != expected_min:
                errors.append(
                    f"confidence_level ({sample.get('confidence_level')}) must equal lowest "
                    f"dimension_confidence ({expected_min})"
                )
    return errors


def run_validation(skill_dir: Path, evals_path: Path | None) -> dict:
    checks: list[dict] = []

    def record(name: str, passed: bool, detail: str) -> None:
        checks.append({"check": name, "passed": passed, "detail": detail})

    skill_md = skill_dir / "SKILL.md"
    schema_path = skill_dir / "assets" / "output.schema.json"
    sample_path = skill_dir / "assets" / "sample-output.json"

    record("skill_md_exists", skill_md.is_file(), str(skill_md))
    record("schema_exists", schema_path.is_file(), str(schema_path))
    record("sample_exists", sample_path.is_file(), str(sample_path))

    if not skill_md.is_file():
        return {"passed": False, "checks": checks}

    skill_text = skill_md.read_text(encoding="utf-8")
    size_bytes = len(skill_text.encode("utf-8"))
    record(
        "frontmatter_valid",
        *check_frontmatter(skill_text),
    )
    record(
        "lean_token_budget",
        size_bytes <= MAX_SKILL_BYTES,
        f"{size_bytes} bytes (~{size_bytes // 4} tokens), limit {MAX_SKILL_BYTES} bytes",
    )

    for section in REQUIRED_SECTIONS:
        record(
            f"section:{section}",
            f"## {section}" in skill_text,
            "present" if f"## {section}" in skill_text else "missing heading",
        )

    ok_links, broken_links = check_relative_links(skill_md, skill_text)
    record(
        "relative_links_valid",
        len(broken_links) == 0,
        f"{len(ok_links)} ok, {len(broken_links)} broken"
        + (f" ({', '.join(broken_links)})" if broken_links else ""),
    )

    # Keyless check across SKILL.md and references/
    key_hits: list[str] = []
    md_files = [skill_md] + sorted((skill_dir / "references").glob("*.md"))
    for md in md_files:
        hit = FORBIDDEN_KEY_PATTERN.search(md.read_text(encoding="utf-8"))
        if hit:
            key_hits.append(f"{md.name}:{hit.group(0)}")
    record(
        "keyless_invariant",
        len(key_hits) == 0,
        "no required API keys found" if not key_hits else f"found: {', '.join(key_hits)}",
    )

    if schema_path.is_file() and sample_path.is_file():
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        sample = json.loads(sample_path.read_text(encoding="utf-8"))
        props = schema.get("properties", {})
        missing_schema = [f for f in REQUIRED_SCHEMA_FIELDS if f not in props]
        record(
            "schema_governance_fields",
            len(missing_schema) == 0,
            "all required fields present" if not missing_schema else f"missing: {', '.join(missing_schema)}",
        )
        sample_errors = validate_sample_against_required(sample, schema)
        record(
            "sample_output_valid",
            len(sample_errors) == 0,
            "valid" if not sample_errors else "; ".join(sample_errors),
        )

    resolved_evals = evals_path or (skill_dir.parent.parent / "evals" / "eval_cases.json")
    if resolved_evals.is_file():
        eval_data = json.loads(resolved_evals.read_text(encoding="utf-8"))
        seen_types = {c.get("type") for c in eval_data.get("cases", [])}
        missing_types = sorted(REQUIRED_EVAL_TYPES - seen_types)
        record(
            "eval_cases_coverage",
            len(missing_types) == 0,
            f"covered {sorted(seen_types)}" if not missing_types else f"missing: {', '.join(missing_types)}",
        )
    else:
        record("eval_cases_coverage", False, f"not found: {resolved_evals}")

    passed = all(c["passed"] for c in checks)
    return {"passed": passed, "skill_dir": str(skill_dir), "checks": checks}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Validate procurement-pilot Agent Skill structure, links, keyless rules, schema, and evals.",
        epilog="Example: python3 scripts/validate_skill.py --skill-dir skills/procurement-pilot --json",
    )
    parser.add_argument("--skill-dir", required=True, help="Path to the skill directory containing SKILL.md")
    parser.add_argument("--evals", default=None, help="Optional path to eval_cases.json")
    parser.add_argument("--json", action="store_true", help="Emit machine-readable JSON output")
    args = parser.parse_args(argv)

    skill_dir = Path(args.skill_dir)
    if not skill_dir.is_dir():
        print(f"Error: skill directory not found: {skill_dir}", file=sys.stderr)
        return 2

    evals_path = Path(args.evals) if args.evals else None
    result = run_validation(skill_dir, evals_path)

    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"Validating skill: {skill_dir.name}")
        print("-" * 56)
        for c in result["checks"]:
            tag = "OK" if c["passed"] else "FAIL"
            print(f"[{tag:4s}] {c['check']}: {c['detail']}")
        print("-" * 56)
        print(f"[RESULT] {'PASS' if result['passed'] else 'FAIL'}")

    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
