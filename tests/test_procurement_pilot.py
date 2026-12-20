"""Hermetic unit tests for procurement-pilot validator and TCO calculator."""

from __future__ import annotations

import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _load_module(name: str, rel_path: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel_path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


validator = _load_module("validate_skill", "scripts/validate_skill.py")
tco_calc = _load_module("tco_calc", "scripts/tco_calc.py")


class TestValidateSkill(unittest.TestCase):
    def test_repo_skill_passes_all_checks(self) -> None:
        res = validator.run_validation(
            ROOT / "skills" / "procurement-pilot",
            ROOT / "evals" / "eval_cases.json",
        )
        failed = [c for c in res["checks"] if not c["passed"]]
        self.assertTrue(res["passed"], f"Failed checks: {failed}")

    def test_broken_link_fails_validation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            skill_dir = Path(tmp) / "dummy"
            (skill_dir / "references").mkdir(parents=True)
            (skill_dir / "assets").mkdir(parents=True)
            (skill_dir / "SKILL.md").write_text(
                "---\nname: x\ndescription: y\n---\n"
                "## Keyless Invariant\nSee [missing](references/nope.md)\n",
                encoding="utf-8",
            )
            res = validator.run_validation(skill_dir, Path(tmp) / "none.json")
            by_name = {c["check"]: c for c in res["checks"]}
            self.assertFalse(by_name["relative_links_valid"]["passed"])

    def test_cli_json_exit_zero(self) -> None:
        code = validator.main(["--skill-dir", str(ROOT / "skills" / "procurement-pilot"), "--json"])
        self.assertEqual(code, 0)


class TestTcoCalc(unittest.TestCase):
    def test_landed_tco_and_budget_elimination(self) -> None:
        payload = {
            "currency": "IDR",
            "budget_cap": 15000000,
            "weights": {"spec": 40, "tco": 40, "warranty": 20},
            "candidates": [
                {
                    "name": "ThinkPad E14",
                    "must_have_pass": True,
                    "unit_price": 23000000,
                    "quantity": 1,
                    "scores": {"spec": 98, "tco": 20, "warranty": 95},
                },
                {
                    "name": "IdeaPad Slim 3",
                    "must_have_pass": True,
                    "unit_price": 11500000,
                    "quantity": 1,
                    "shipping_and_insurance": 100000,
                    "rebates_and_resale": 2000000,
                    "scores": {"spec": 85, "tco": 90, "warranty": 90},
                },
                {
                    "name": "Budget Entry",
                    "must_have_pass": True,
                    "unit_price": 9500000,
                    "quantity": 1,
                    "shipping_and_insurance": 100000,
                    "rebates_and_resale": 1000000,
                    "scores": {"spec": 75, "tco": 95, "warranty": 65},
                },
                {
                    "name": "Gray Market Offer",
                    "must_have_pass": False,
                    "unit_price": 8000000,
                    "quantity": 1,
                    "scores": {"spec": 70, "tco": 99, "warranty": 10},
                },
            ],
        }
        result = tco_calc.evaluate_candidates(payload)
        self.assertEqual([c["name"] for c in result["ranked"]], ["IdeaPad Slim 3", "Budget Entry"])
        self.assertEqual(result["ranked"][0]["landed_tco"], 9600000.0)
        self.assertEqual(result["ranked"][0]["weighted_score"], 88.0)
        elim_names = {c["name"] for c in result["eliminated"]}
        self.assertEqual(elim_names, {"ThinkPad E14", "Gray Market Offer"})
        self.assertEqual(result["fair_price_band"]["aspirational"], 8600000.0)
        self.assertEqual(result["fair_price_band"]["walk_away"], 15000000.0)

    def test_gate_1_rejects_bad_weights(self) -> None:
        with self.assertRaisesRegex(ValueError, "Gate #1 failed"):
            tco_calc.evaluate_candidates(
                {
                    "weights": {"spec": 50, "tco": 40},
                    "candidates": [{"name": "A", "unit_price": 100, "scores": {"spec": 50, "tco": 50}}],
                }
            )

    def test_cli_json_roundtrip(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "c.json"
            p.write_text(
                json.dumps(
                    {
                        "currency": "IDR",
                        "weights": {"spec": 50, "tco": 50},
                        "candidates": [
                            {"name": "A", "unit_price": 1000, "scores": {"spec": 80, "tco": 90}}
                        ],
                    }
                ),
                encoding="utf-8",
            )
            self.assertEqual(tco_calc.main(["--input", str(p), "--json"]), 0)


if __name__ == "__main__":
    unittest.main()
