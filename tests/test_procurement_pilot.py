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
vendor_audit = _load_module("vendor_audit", "scripts/vendor_audit.py")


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

    def test_risk_adjusted_and_near_tie_flag(self) -> None:
        payload = {
            "currency": "IDR",
            "weights": {"spec": 50, "tco": 50},
            "candidates": [
                {
                    "name": "High Risk",
                    "unit_price": 1000,
                    "supply_risk_score": 5.0,
                    "scores": {"spec": 90, "tco": 90},
                },
                {
                    "name": "Low Risk A",
                    "unit_price": 1200,
                    "supply_risk_score": 1.0,
                    "scores": {"spec": 80, "tco": 80},
                },
                {
                    "name": "Low Risk B",
                    "unit_price": 1250,
                    "supply_risk_score": 1.0,
                    "scores": {"spec": 78, "tco": 78},
                },
            ],
        }
        res = tco_calc.evaluate_candidates(payload)
        self.assertEqual(res["ranked"][0]["name"], "Low Risk A")
        self.assertEqual(res["ranked"][0]["risk_adjusted_score"], 72.0)
        self.assertEqual(res["ranked"][2]["name"], "High Risk")
        self.assertEqual(res["ranked"][2]["risk_adjusted_score"], 45.0)
        self.assertTrue(res["near_tie_flag"])
        self.assertEqual(res["top_margin"], 1.8)


class TestVendorAudit(unittest.TestCase):
    def test_duplicate_cover_bid_and_free_email(self) -> None:
        vendors = [
            {
                "name": "PT Alpha Mandiri",
                "phone": "+62 812-3456-7890",
                "email": "sales@alpha-example.co.id",
                "npwp": "01.234.567.8-901.000",
                "iban": "DE89370400440532013000",
            },
            {
                "name": "CV Beta Sejahtera",
                "phone": "6281234567890",
                "email": "bid@gmail.com",
                "npwp": "12345",
                "iban": "DE89370400440532013001",
            },
        ]
        res = vendor_audit.audit_vendors(vendors, mode="B2B", watchlist=["PT Alfa Mandiri"], fuzzy_threshold=2)
        self.assertTrue(res["has_red_flags"])
        checks = {f["check"] for f in res["flags"]}
        self.assertIn("duplicate_phone", checks)
        self.assertIn("free_email_b2b", checks)
        self.assertIn("npwp_format", checks)
        self.assertIn("iban_checksum", checks)
        self.assertIn("watchlist_match", checks)

    def test_clean_vendors_pass(self) -> None:
        vendors = [
            {
                "name": "PT Satu Nusantara",
                "phone": "0215551111",
                "email": "procurement@satunusantara.co.id",
                "npwp": "0123456789012345",
                "iban": "GB29NWBK60161331926819",
            },
            {
                "name": "PT Dua Teknologi",
                "phone": "0215552222",
                "email": "sales@duateknologi.co.id",
                "npwp": "0987654321098765",
            },
        ]
        res = vendor_audit.audit_vendors(vendors, mode="B2B")
        self.assertFalse(res["has_red_flags"])
        self.assertEqual(res["flags"], [])


if __name__ == "__main__":
    unittest.main()
