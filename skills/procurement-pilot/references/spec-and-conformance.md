# Vendor-Neutral Specification & Conformance Matrix

Always decide **what must be true** before asking **where it is cheapest**.

## 1. Build a Vendor-Neutral Spec

Assign stable requirement IDs (`REQ-01`, `REQ-02`, ...) and separate four buckets:

- **`must_have`**: Objective pass/fail constraints (e.g., `RAM >= 16 GB`, `official local warranty >= 1 year`, `supports invoice/faktur pajak`, `max budget <= IDR 15,000,000`).
- **`nice_to_have`**: Scored trade-offs (e.g., weight `< 1.3 kg`, OLED screen, onsite service, faster SLA).
- **`dealbreakers`**: Hard disqualifiers (e.g., gray-market no-warranty, lock-in with no data export, unverified prepay-only account, incompatible voltage/plug/API).
- **`not_required`**: Incidental attributes explicitly excluded so they do not silently filter out better-value options.

For **services**, replace physical specs with:
- Scope & concrete deliverables (acceptance criteria)
- Timeline / milestones & delivery format
- Ownership / IP rights & confidentiality
- Revision rounds, SLA response time, and support window
- Exclusions (what is *not* included in the quoted fee)

## 2. Normalization Rules (Apples-to-Apples)

Normalize every candidate before scoring:
- **Units & quantities**: e.g., per-unit vs pack-of-10, metric tons vs kg, hours vs fixed-scope, monthly vs annual SaaS.
- **Currency**: Convert to the user's target currency and record the reference exchange rate and date (or mark conversion `unverified`).
- **Tax & delivery**: Distinguish tax-exclusive vs tax-inclusive (`PPN`/VAT), and delivery terms (`EXW`, `FOB`, `CIF`, `DDP` or door-to-door shipping).
- **Duration**: Normalize warranty, support, and subscription periods to the same TCO horizon (e.g., 3 years).

## 3. Conformance Scoring

Score every requirement ID strictly as:

| Status | Meaning |
|---|---|
| `Pass` | Verified directly against primary datasheet, official listing, or written vendor quote. |
| `Fail` | Verified **not** to meet the requirement (eliminates candidate if `must_have` or `dealbreaker`). |
| `Partial` | Meets core intent with a caveat or missing sub-condition (explain gap plainly). |
| `Unknown` | Evidence missing, ambiguous, or blocked. **Never guess `Pass`.** |

## 4. Elimination Order

1. Eliminate `Fail` on any `dealbreaker`.
2. Eliminate `Fail` on any `must_have` (including hard budget cap).
3. Rank only surviving candidates (keep `Unknown`-heavy candidates clearly flagged as *conditional / verify before buying*).
4. Always list eliminated candidates and the single decisive reason so the user can audit trade-offs.
