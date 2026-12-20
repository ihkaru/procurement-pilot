#!/usr/bin/env python3
"""Deterministic landed-cost TCO and weighted supplier scoring calculator (stdlib only).

Prevents LLM arithmetic drift and enforces Hard Gate #1 (weights must sum to 100)
and budget/must-have elimination before ranking.

Input JSON shape:
{
  "currency": "IDR",
  "budget_cap": 15000000,
  "weights": {"conformance": 35, "tco": 35, "warranty": 15, "trust": 15},
  "candidates": [
    {
      "name": "Option A",
      "must_have_pass": true,
      "unit_price": 11500000,
      "quantity": 1,
      "tax_and_duties": 0,
      "shipping_and_insurance": 50000,
      "setup_and_accessories": 0,
      "recurring_costs": 0,
      "risk_or_exit_cost": 0,
      "rebates_and_resale": 0,
      "scores": {"conformance": 90, "tco": 85, "warranty": 80, "trust": 85},
      "supply_risk_score": 0
    }
  ]
}

Optional field per candidate:
  "supply_risk_score": float in [0, 10] — applies bottleneck risk adjustment:
      risk_adjusted_score = weighted_score * (1 - supply_risk_score / 10)
  Output includes "near_tie_flag": true when the gap between rank #1 and #2 is < 5% (5 points).

Exit codes:
  0 = success
  1 = validation/gate error (e.g., weights != 100 or malformed fields)
  2 = file / CLI error
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def compute_landed_tco(candidate: dict) -> float:
    unit_price = float(candidate["unit_price"])
    qty = float(candidate.get("quantity", 1))
    if unit_price < 0 or qty <= 0:
        raise ValueError(f"Invalid unit_price/quantity for candidate '{candidate.get('name')}'")
    additions = (
        float(candidate.get("tax_and_duties", 0))
        + float(candidate.get("shipping_and_insurance", 0))
        + float(candidate.get("setup_and_accessories", 0))
        + float(candidate.get("recurring_costs", 0))
        + float(candidate.get("risk_or_exit_cost", 0))
    )
    deductions = float(candidate.get("rebates_and_resale", 0))
    return round((unit_price * qty) + additions - deductions, 2)


def evaluate_candidates(payload: dict) -> dict:
    weights = payload.get("weights")
    if not isinstance(weights, dict) or not weights:
        raise ValueError("Gate #1 failed: 'weights' must be a non-empty object")
    weight_total = sum(float(v) for v in weights.values())
    if abs(weight_total - 100.0) > 1e-6:
        raise ValueError(f"Gate #1 failed: weights must sum to 100 (got {weight_total})")

    budget_cap = payload.get("budget_cap")
    candidates = payload.get("candidates", [])
    if not isinstance(candidates, list) or not candidates:
        raise ValueError("'candidates' must be a non-empty list")

    ranked: list[dict] = []
    eliminated: list[dict] = []

    for c in candidates:
        name = c["name"]
        tco = compute_landed_tco(c)
        qty = float(c.get("quantity", 1))
        per_unit_landed = round(tco / qty, 2)

        if not c.get("must_have_pass", True):
            eliminated.append({"name": name, "landed_tco": tco, "reason": "failed_must_have"})
            continue
        if budget_cap is not None and per_unit_landed > float(budget_cap):
            eliminated.append(
                {
                    "name": name,
                    "landed_tco": tco,
                    "per_unit_landed": per_unit_landed,
                    "reason": f"exceeds_budget_cap ({per_unit_landed} > {budget_cap})",
                }
            )
            continue

        scores = c.get("scores", {})
        weighted_score = 0.0
        for criterion, w in weights.items():
            if criterion not in scores:
                raise ValueError(f"Candidate '{name}' missing score for criterion '{criterion}'")
            s = float(scores[criterion])
            if s < 0 or s > 100:
                raise ValueError(f"Score '{criterion}' for '{name}' must be in [0, 100] (got {s})")
            weighted_score += s * (float(w) / 100.0)

        risk_score = float(c.get("supply_risk_score", 0.0))
        if risk_score < 0.0 or risk_score > 10.0:
            raise ValueError(f"supply_risk_score for '{name}' must be in [0, 10] (got {risk_score})")
        risk_adjusted = round(weighted_score * (1.0 - risk_score / 10.0), 2)

        ranked.append(
            {
                "name": name,
                "landed_tco": tco,
                "per_unit_landed": per_unit_landed,
                "weighted_score": round(weighted_score, 2),
                "supply_risk_score": risk_score,
                "risk_adjusted_score": risk_adjusted,
                "unverified_fields": c.get("unverified_fields", []),
            }
        )

    ranked.sort(key=lambda item: (-item["risk_adjusted_score"], -item["weighted_score"], item["landed_tco"]))
    near_tie_flag = False
    top_margin = None
    if len(ranked) >= 2:
        top_margin = round(ranked[0]["risk_adjusted_score"] - ranked[1]["risk_adjusted_score"], 2)
        near_tie_flag = top_margin < 5.0

    tcos = sorted(item["landed_tco"] for item in ranked)
    fair_band = None
    if tcos:
        mid = len(tcos) // 2
        median = tcos[mid] if len(tcos) % 2 == 1 else round((tcos[mid - 1] + tcos[mid]) / 2.0, 2)
        fair_band = {
            "aspirational": tcos[0],
            "target": median,
            "walk_away": float(budget_cap) if budget_cap is not None else tcos[-1],
        }

    return {
        "currency": payload.get("currency", "IDR"),
        "budget_cap": budget_cap,
        "fair_price_band": fair_band,
        "near_tie_flag": near_tie_flag,
        "top_margin": top_margin,
        "ranked": ranked,
        "eliminated": eliminated,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Compute deterministic landed-cost TCO and weighted supplier scores.",
        epilog="Example: python3 scripts/tco_calc.py --input candidates.json --json",
    )
    parser.add_argument("--input", required=True, help="Path to input JSON file")
    parser.add_argument("--json", action="store_true", help="Emit JSON output")
    args = parser.parse_args(argv)

    in_path = Path(args.input)
    if not in_path.is_file():
        print(f"Error: input file not found: {in_path}", file=sys.stderr)
        return 2

    try:
        payload = json.loads(in_path.read_text(encoding="utf-8"))
        result = evaluate_candidates(payload)
    except (ValueError, KeyError, json.JSONDecodeError) as exc:
        print(f"Validation error: {exc}", file=sys.stderr)
        return 1

    if args.json:
        print(json.dumps(result, indent=2))
    else:
        cur = result["currency"]
        print(f"Currency: {cur} | Budget cap: {result['budget_cap']}")
        print("Ranked candidates:")
        for idx, item in enumerate(result["ranked"], start=1):
            print(f"  {idx}. {item['name']} — score={item['weighted_score']} | TCO={cur} {item['landed_tco']:,.2f}")
        if result["eliminated"]:
            print("Eliminated:")
            for item in result["eliminated"]:
                print(f"  - {item['name']}: {item['reason']} (TCO={cur} {item['landed_tco']:,.2f})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
