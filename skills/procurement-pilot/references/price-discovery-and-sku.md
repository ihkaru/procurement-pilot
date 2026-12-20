# 8-Tier Fair-Price Discovery & SKU-Price Audit

A single sticker price is rarely the real price. Track relevant tiers, compare ≥ 3 independent channels, and audit every SKU before locking a target price.

## 1. The Eight Price Tiers

| Tier | Definition | When to Use |
|---|---|---|
| **MSRP / List** | Manufacturer or vendor's published anchor price. | Baseline only — often inflated to exaggerate discounts. |
| **Street** | Actual advertised price across authorized sellers/providers. | Core market benchmark. |
| **Net** | Out-of-pocket after real coupons, cashback, rebates, or negotiated discounts (plus tax & shipping). | **Primary decision anchor.** |
| **Refurb / Open-Box / B-Stock** | Restored or returned units with shorter/verified warranty (typically 10–30% below new). | Good for non-critical leverage buys when warranty ≥ 90 days. |
| **Used / Secondary** | Actual *completed/sold* transactions (not asking prices). | Resale-value truth tier and low-budget alternatives. |
| **Gray Market / Parallel Import** | Genuine item via unauthorized channel (10–25% cheaper, often zero local warranty). | Flag warranty/compliance risk explicitly; reject if `must_have` requires official warranty. |
| **Bundle** | Packaged with accessories, software, or extended warranty. | Unbundle value: subtract only items you *actually* needed. |
| **Trade-In / Residual** | Buyback credit or realistic end-of-horizon resale value. | Offset multi-year TCO. |

For **services**, map tiers to:
- Standard rate card (list) vs market freelance/agency street range vs negotiated fixed-fee/retainer net vs milestone-based bundle.

## 2. Fair-Price Band

Synthesize collected quotes into three actionable anchors:
- **Aspirational**: Bottom credible authorized quote / seasonal low (target opening bid).
- **Target**: Median authorized net landed price matching full spec.
- **Walk-Away**: Ceiling above which switching, waiting, or downgrading scope makes more sense (capped by user budget).

## 3. The 3-Quote Rule

Gather **≥ 3 independent suppliers/channels** per shortlisted item or service scope:
- Avoid treating 3 listings from the same distributor/reseller storefront as independent quotes.
- For genuine `bottleneck` items where fewer than 3 sellers exist, document why and corroborate against international or adjacent substitutes.

## 4. Anti-"Starting-From" SKU Audit (Hard Gate #2)

A classic procurement error is recording a price that does **not** belong to the required specification (e.g., recording a 60 ml bottle's price for a 250 ml requirement, a handle-only accessory price for a full tool, an 8 GB RAM variant for a 16 GB requirement, or an annual-billing per-seat teaser rate as a monthly total).

Before marking any price `verified`:
1. Confirm the **exact listing title + variant/SKU selector** (capacity, RAM/SSD, size, pack count, license tier, seat count).
2. Watch for **masked/obfuscated prices**, range labels (`RpX – RpY`), or *"mulai dari / starting at"* headers — these are **not** target SKU prices.
3. Confirm whether price includes **tax (PPN/VAT)**, **shipping/freight**, **installation**, and **minimum order quantity (MOQ)**.
4. Record the source verification status:
   - `verified_sku` — exact target variant + net terms confirmed on primary page or written quote.
   - `range_snippet` — search result or category range only (must spot-check before purchase).
   - `list_only` — sticker/MSRP without net/promo/tax check.
   - `blocked` — login wall, bot challenge, or region-locked page.
   - `unverified` — single uncorroborated source or mismatched/unclear SKU.
