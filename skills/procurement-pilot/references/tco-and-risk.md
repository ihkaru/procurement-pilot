# Landed-Cost TCO, Risk & Adversarial Verification

Never rank options on sticker price alone. Compute total cost of ownership (TCO) over a stated horizon and stress-test the winner before recommending it.

## 1. Landed-Cost TCO Formula

```text
TCO = (unit_price * quantity)
    + tax_and_duties          # PPN, VAT, import duty, withholding if buyer-borne
    + shipping_and_insurance  # freight, handling, transit insurance
    + setup_and_accessories   # adapters, onboarding, migration, installation
    + recurring_costs         # maintenance, consumables, energy, support, renewals over horizon
    + risk_or_exit_cost       # expected failure/downtime reserve, migration/cancellation fee
    - rebates_and_resale      # confirmed rebates, trade-in, realistic end-of-horizon residual
```

Rules:
- Always state the **horizon** (e.g., `36 months` for laptops, `12 months` for SaaS/services, `0 months` for one-off consumables).
- **Never hide unknown costs as zero silently.** If shipping or tax is unknown, either enter `0` *and* explicitly list `"shipping_unconfirmed"` / `"tax_unconfirmed"` in `data_gaps` and `assumptions`.
- When Python is available, delegate arithmetic to `scripts/tco_calc.py --input <file.json> --json` so totals and weighted scores are deterministic and reproducible.

## 2. Dual-Axis Severity (Risk × Business Impact)

Rate every flagged risk on both axes so minor legal quirks don't drown out deal-breaking operational hazards:

| Risk Level | Business Impact: Low | Business Impact: Medium | Business Impact: High |
|---|---|---|---|
| **High** | `amber` (track) | `red` (mitigate before buy) | `red` (block / escalate) |
| **Medium** | `green` (note) | `amber` (mitigate / clause) | `red` (mitigate before buy) |
| **Low** | `green` (accept) | `green` (accept) | `amber` (contingency plan) |

Common risk vectors to check:
- Single-source / vendor lock-in & data-export friction
- Warranty voiding (gray market / unauthorized importer)
- Hidden uplift / auto-renewal / overage fees
- EOL / discontinued spare parts / poor service center reach
- Counterfeit / bait-and-switch variant risk
- Delivery slip / lead-time exposure

## 3. Adversarial Refutation Pass (High-Stakes Claims)

For any `leverage` (high value) or `strategic` buy, run a quick **refutation pass** against the top candidate before concluding:
- Search specifically for **negative signals**: `"<model/vendor> masalah OR problem OR defect OR recall OR complaint OR scam"`.
- Try to **disprove** every critical `Pass` claim (compatibility, certification, local warranty eligibility, SLA uptime exclusion).
- Verify any "too cheap to be true" quote against gray-market, used/refurb, counterfeit, or accessory-only traps.

## 4. Pre-Mortem (12-Month Failure Check)

Briefly answer: *"Suppose this purchase turned out to be a mistake 12 months from now — what are the 2–3 most likely reasons, and what cheap check prevents each today?"*

Examples:
- Sold without official warranty receipt → demand invoice + serial-number check on brand portal at delivery.
- Renewal jumps 30% in year 2 → require written renewal cap or annual exit notice reminder.
- Spare parts/toner cost exceeds hardware → price consumables across horizon before buying.
