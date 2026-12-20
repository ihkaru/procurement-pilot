# Kraljic Classification, Modes & Hard Gates

Scale research depth to the stakes of the purchase. Never run a 20-page RFP workflow for a cheap commodity, and never casually eyeball a critical service contract.

## 1. Modes

| Mode | Typical Cues | Key Adjustments |
|---|---|---|
| **B2C** | Personal, household, gift, single item | Prioritize net price, official warranty, easy returns, cooling-off pause on big buys. |
| **SME / Freelance** | Small team, studio, project-based | Balance price, tax receipt (invoice/faktur), turnaround time, reliability, and low switching cost. |
| **B2B / Org** | Company, office, PO, RFP, tender, fleet | Enforce formal vendor vetting, tax/PKP/VAT invoice, SLA, multi-year TCO, approval chain, written RFQ, audit trail. |

## 2. Kraljic Matrix (Depth Scaling)

Place the purchase on two axes: **Business / Operational Impact** × **Supply / Switching Risk**.

| Class | Characteristics | Target Depth |
|---|---|---|
| **Routine** (Low impact, Low risk) | Commodities, standard cables, stationery, simple errands | Fast path: 3 quick quotes, exact-SKU check, return policy, pick best net landed price. Skip full AHP/pre-mortem. |
| **Leverage** (High impact, Low risk) | Many interchangeable suppliers (laptops, monitors, standard cloud hosting, printing) | Full 8-tier price scan, strict conformance matrix, landed-cost TCO, weighted scoring, negotiate volume/bundle discounts. |
| **Bottleneck** (Low–Med impact, High risk) | Niche spare parts, proprietary adapters, rare specialists, single-source vendor | Focus on availability, compatibility verification, authorized channels, lead time, and backup/exit plan. Accept 2+ quotes if market is genuinely sparse. |
| **Strategic** (High impact, High risk) | Core software/ERP, critical servers, long-term services, construction/renovation | Full pipeline: formal spec, mandatory weights, vendor vetting, adversarial refutation pass, multi-year TCO + exit cost, SLA review, pre-mortem, formal RFQ, human sign-off gate. |

## 3. Hard Quality Gates

1. **Gate #1 — Pre-Agreed Weights:** Define criterion weights totaling `100%` *before* comparing vendor prices or quotes.
   - Example default for *Leverage goods*: Conformance/Spec Quality `35%`, Landed TCO `35%`, Warranty & After-Sales `15%`, Vendor Trust & Lead Time `15%`.
   - Example default for *Services*: Technical Fit & Portfolio `35%`, Total Cost & Payment Milestones `25%`, SLA & Support `20%`, Track Record & Risk `20%`.
2. **Gate #2 — Exact SKU / Scope Verification:** Do not promote a `list_only`, bundle-ambiguous, or "starting from" price into final ranking without flagging it `unverified`.
3. **Gate #3 — Complete RFQ Before Outreach:** Do not emit a send-ready RFQ missing requirement IDs, quantities/scope, delivery/location, tax treatment, warranty/SLA, or response deadline.
