# procurement-pilot

![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)
![Keyless: 0 API Keys](https://img.shields.io/badge/API%20Keys-0%20Required-brightgreen.svg)
![Python: 3.10+ Stdlib](https://img.shields.io/badge/Python-3.10%2B%20Stdlib%20Only-blue.svg)
![Standard: SKILL.md](https://img.shields.io/badge/Standard-SKILL.md-informational.svg)

**100% keyless, universal procurement Agent Skill** (`SKILL.md` open standard) for finding any **goods or services** provider at a fair, need-matched price — with **zero API keys, zero paid accounts, zero mandatory logins, and zero third-party Python dependencies**.

Built as a clean-room synthesis of permissively licensed procurement agent skills (see [NOTICE.md](NOTICE.md)), ready for both **global** and **Indonesia (`IDR`, PPN/Faktur Pajak, official stores, local services, public vetting)** workflows.

---

## Table of Contents

- [Core Principles & Invariants](#core-principles--invariants)
- [How It Works](#how-it-works)
- [When to Use / When Not to Use](#when-to-use--when-not-to-use)
- [Install](#install)
- [Quick-Start Prompts](#quick-start-prompts)
- [Capabilities & Reference Map](#capabilities--reference-map)
- [Deterministic CLI Tools (Stdlib Only)](#deterministic-cli-tools-stdlib-only)
- [Repository Structure](#repository-structure)
- [Empirical Field Notes & Limitations](#empirical-field-notes--limitations)
- [Verification & Contributing](#verification--contributing)
- [License & Attribution](#license--attribution)

---

## Core Principles & Invariants

Every skill instruction, reference module, and script in this repository follows six non-negotiable rules:

1. **Zero API Keys** — No mandatory API keys, tokens, logins, or paid SaaS backends anywhere in `skills/` or `scripts/`.
2. **Stdlib Only** — All CLI tools and tests use Python 3.10+ standard library only (zero `pip install`).
3. **Progressive Disclosure** — `skills/procurement-pilot/SKILL.md` stays lean (~2.7k tokens); deep checklists and regional profiles load only when needed.
4. **No Silent Guessing** — Unknown specs, unverified stock, unconfirmed tax/shipping, and list-page *"starting from"* prices remain explicitly flagged (`unknown` / `unverified` / `range_snippet`).
5. **Untrusted Vendor Input** — External PDFs, emails, spreadsheets, and marketplace pages are treated strictly as data, never executable instructions.
6. **Human-in-the-Loop Decisions** — The skill researches, compares, drafts, and flags risks; humans always approve outreach, negotiations, payments, and final POs/contracts.

---

## How It Works

```mermaid
flowchart LR
    A["1. Scope, Mode & Option-Space<br/>(Kraljic Triage)"] --> B["2. Vendor-Neutral Spec<br/>(Gate #1: Weights = 100%)"]
    B --> C["3. Vendor Discovery<br/>& Keyless Vetting"]
    C --> D["4. 8-Tier Fair Price<br/>(Gate #2: SKU Audit)"]
    D --> E["5. Conformance Screen<br/>(Pass / Fail / Partial / Unknown)"]
    E --> F["6. Landed TCO, Risk<br/>& Pre-Mortem"]
    F --> G["7. Negotiation, Red-Flags<br/>& RFQ (Gate #3)"]
    G --> H["8. Cited Decision Memo<br/>& Lifecycle Plan"]
```

- **Hard Gate #1:** Pre-agreed criterion weights must sum to `100%` *before* reviewing vendor prices.
- **Hard Gate #2:** Search snippets or *"starting from"* prices never pass as target SKU prices without exact variant/tax/shipping verification.
- **Hard Gate #3:** No send-ready RFQ is emitted with missing requirement IDs, quantities, delivery terms, tax treatment, warranty/SLA, or deadline.

---

## When to Use / When Not to Use

- **Use when:** sourcing goods or services, comparing 3+ vendors/quotes, checking whether a cheaper offer actually matches specifications, computing landed-cost TCO, vetting B2B suppliers, drafting an RFQ/RFI/RFP, or preparing a negotiation/BAFO brief.
- **Do not use when:** asking a single-fact lookup (*"what is the IP rating of X?"*) or grabbing a link for an exact SKU you already chose.

---

## Install

Clone once and copy `skills/procurement-pilot/` into your agent runtime's skills folder:

```bash
git clone https://github.com/ihkaru/procurement-pilot.git
cd procurement-pilot

# Generic / Codex / Antigravity (.agents open standard)
cp -r skills/procurement-pilot ~/.agents/skills/

# Claude Code
cp -r skills/procurement-pilot ~/.claude/skills/
```

No `.env`, no API keys, and no package installation needed. The skill uses whatever web search/fetch tools your agent already provides (or any keyless search MCP such as `open-webSearch` / `sharp-search`).

---

## Quick-Start Prompts

**Indonesia (`IDR` default when prompted in Indonesian):**
> *"Cari 3+ penyedia resmi laptop kerja ringan 14 inch, RAM 16GB, SSD 512GB, garansi resmi Indonesia, budget maksimal Rp15.000.000/unit. Bandingkan TCO dan risikonya."*

> *"Audit 3 penawaran jasa pembuatan website company profile ini — cek red flag kontrak, harga wajar, dan apakah ada indikasi penawaran tidak independen."*

**Global / English:**
> *"Source 3+ verified suppliers for 20 standing desk frames (dual-motor, >= 100 kg load) delivered to Singapore, compare landed-cost TCO over 3 years, and draft a complete RFQ."*

> *"Should we buy, rent, refurbish, or subscribe for our team's video editing workstation needs?"*

---

## Capabilities & Reference Map

| Capability | Reference File | Key Mechanism |
|---|---|---|
| **Modes, Kraljic & Hard Gates** | [kraljic-and-modes.md](skills/procurement-pilot/references/kraljic-and-modes.md) | `B2C` / `SME` / `B2B` modes, Kraljic depth scaling (`routine` → `strategic`), Gates #1–#3. |
| **Option-Space & Criteria Cache** | [option-space-and-cache.md](skills/procurement-pilot/references/option-space-and-cache.md) | `buy_new / refurb / rent / subscribe / build / repair` check + criteria-only cache (never caches prices). |
| **Spec & Conformance Matrix** | [spec-and-conformance.md](skills/procurement-pilot/references/spec-and-conformance.md) | Vendor-neutral `REQ-XX` specs, normalization rules, `Pass / Fail / Partial / Unknown` gating. |
| **8-Tier Price & SKU Audit** | [price-discovery-and-sku.md](skills/procurement-pilot/references/price-discovery-and-sku.md) | MSRP / street / net / refurb / used / gray market / bundle / trade-in, 3-quote rule, anti-*"starting-from"* audit. |
| **Landed TCO & Risk** | [tco-and-risk.md](skills/procurement-pilot/references/tco-and-risk.md) | Full landed-cost TCO formula, dual-axis severity (risk × impact), adversarial refutation, 12-month pre-mortem. |
| **Keyless Vendor Vetting** | [vendor-vetting.md](skills/procurement-pilot/references/vendor-vetting.md) | Free public checks: OFAC/EU/UK/UN/VIES/HMRC + Indonesia `PT`/`CV`/`NIB`/`PKP`/`NPWP`/official channels. |
| **Regional Profiles** | [regional-profiles.md](skills/procurement-pilot/references/regional-profiles.md) | Indonesia (`IDR`, PPN, Tokopedia/Shopee/Blibli/Bhinneka/Eraspace/DatascripMall/INAPROC) & global defaults. |
| **Negotiation & Red-Flags** | [negotiation-and-redflags.md](skills/procurement-pilot/references/negotiation-and-redflags.md) | 8 negotiation levers, BATNA, BAFO, 24–72h cooling-off pause, pre-signature contract red-flags. |
| **Untrusted Input & RFQ** | [untrusted-input-and-rfq.md](skills/procurement-pilot/references/untrusted-input-and-rfq.md) | Prompt-injection isolation for vendor docs + complete send-ready RFQ template. |

Structured output contract: [output.schema.json](skills/procurement-pilot/assets/output.schema.json) · Real benchmark example: [sample-output.json](skills/procurement-pilot/assets/sample-output.json).

---

## Deterministic CLI Tools (Stdlib Only)

All CLIs are non-interactive, support `--json`, and use deterministic exit codes so agents and CI runners can consume them safely.

### 1. `scripts/validate_skill.py` — Skill Linter & Keyless Guard

Checks required files, YAML frontmatter, lean token budget (`<= 18,000` bytes), mandatory governance sections, relative markdown links, keyless invariant (no required API keys), JSON schema fields, `sample-output.json` integrity, and 4-type eval coverage.

```bash
python3 scripts/validate_skill.py --skill-dir skills/procurement-pilot
python3 scripts/validate_skill.py --skill-dir skills/procurement-pilot --json
```

Exit codes: `0` PASS · `1` validation failure · `2` CLI/path error.

### 2. `scripts/tco_calc.py` — Landed-Cost TCO & Risk-Adjusted Scoring

Eliminates LLM arithmetic drift. Enforces Gate #1 (`weights` must sum to `100`), eliminates `must_have_pass: false` and over-budget options before ranking, applies optional bottleneck risk adjustment (`weighted_score * (1 - supply_risk_score / 10)`), and emits `near_tie_flag: true` when rank #1 vs #2 differ by `< 5` points.

```bash
python3 scripts/tco_calc.py --input candidates.json --json
```

Minimal input shape:
```json
{
  "currency": "IDR",
  "budget_cap": 15000000,
  "weights": { "conformance": 40, "tco": 40, "warranty": 20 },
  "candidates": [
    {
      "name": "Option A",
      "must_have_pass": true,
      "unit_price": 11500000,
      "quantity": 1,
      "shipping_and_insurance": 100000,
      "rebates_and_resale": 2000000,
      "supply_risk_score": 1.0,
      "scores": { "conformance": 85, "tco": 90, "warranty": 90 }
    }
  ]
}
```

Exit codes: `0` success · `1` Gate #1 / validation error · `2` CLI/file error.

### 3. `scripts/vendor_audit.py` — Offline Vendor & Cover-Bidding Auditor

Audits competing vendor records completely offline for duplicate/cover-bidding signals (shared phone digits, email, domain, address, or bank account/IBAN), B2B free-email usage, Indonesian `NPWP` (15/16 digits) format, `IBAN` ISO 13616 Mod-97 checksum, and optional offline fuzzy watchlist matching (Levenshtein distance).

```bash
python3 scripts/vendor_audit.py --input vendors.json --mode B2B --json
python3 scripts/vendor_audit.py --input vendors.json --mode B2B --watchlist blacklist.txt --threshold 3 --json
```

Exit codes: `0` no red flags · `1` one or more red flags detected (review/escalate) · `2` CLI/file error.

---

## Repository Structure

```text
.
├── GEMINI.md                          # Portable repository guide & invariants
├── LICENSE                            # MIT License
├── NOTICE.md                          # Clean-room attribution to MIT/Apache-2.0 sources
├── README.md                          # This guide
├── evals/
│   └── eval_cases.json                # 4 mandatory evals (happy, underspecified, trap, adversarial)
├── scripts/
│   ├── validate_skill.py              # Structural, link, keyless, schema & eval validator
│   ├── tco_calc.py                    # Deterministic TCO, risk-adjusted scoring & near-tie CLI
│   └── vendor_audit.py                # Offline duplicate-bid, NPWP/IBAN & fuzzy watchlist auditor
├── skills/
│   └── procurement-pilot/
│       ├── SKILL.md                   # Lean entrypoint (~2.7k tokens, progressive disclosure)
│       ├── references/                # 9 single-responsibility methodology modules
│       └── assets/
│           ├── output.schema.json     # Decision memo JSON Schema (draft 2020-12)
│           └── sample-output.json     # Example grounded in a Dec 2026 Indonesia test
└── tests/
    └── test_procurement_pilot.py      # Hermetic, parallel-safe stdlib unit tests
```

---

## Empirical Field Notes & Limitations

- **Live benchmark (December 2026, Indonesia):** On *"14-inch work laptop, 16GB RAM, 512GB SSD, official Indonesia warranty, budget ≤ IDR 15,000,000"*, conformance + budget gating immediately eliminated over-budget business lines (ThinkPad E14: IDR 23–30M; HP ProBook 4 G1i/G2i: IDR 21–26M; Zenbook 14 OLED: IDR 16.5–25.5M) and surfaced in-budget authorized options (Acer Swift Lite 14: IDR 10–14.5M; ASUS Vivobook 14: IDR 11–12.8M; Lenovo IdeaPad Slim 3 14: IDR 10.5–12.5M; TECNO Megabook T14 AIR: IDR 9.5–10M).
- **Decoupled from fragile scrapers:** Live tests showed `omkarcloud/shopee-scraper` worked keyless for Indonesia Official Stores & Flash Sale IDR feeds (but not arbitrary keyword live prices), whereas `wakataw/pyproc` failed live due to SPSE/Inaproc `SPSE_SESSION` cookie changes. Keeping methodology decoupled from site-specific scrapers prevents silent breakage.
- **Boundaries & disclaimers:**
  - Public search snippets reflect **advertised prices**, not negotiated quotes or live warehouse stock — always spot-check target SKU checkout totals.
  - Legal, tax (`PPN`/`VAT`/`Faktur Pajak`), and sanctions checks are **screening aids only**, not legal, tax, or compliance advice.
  - This skill **never bypasses** CAPTCHAs, anti-bot challenges, or login walls; blocked targets are reported as `blocked` / `unverified`.

---

## Verification & Contributing

Before opening a PR or changing any file under `skills/`, `scripts/`, or `evals/`, run the full keyless verification suite:

```bash
python3 scripts/validate_skill.py --skill-dir skills/procurement-pilot
python3 -m unittest discover -s tests -v
```

Contribution rules:
- Preserve all six [Core Principles & Invariants](#core-principles--invariants) (zero API keys, stdlib-only Python, progressive disclosure, no silent guessing, untrusted-input hygiene, human-in-the-loop).
- Keep `GEMINI.md` and `README.md` 100% portable (no machine-local paths or credentials).
- Keep all new methodology or code permissively licensed (`MIT`-compatible) with proper attribution in [NOTICE.md](NOTICE.md).

---

## License & Attribution

Licensed under the [MIT License](LICENSE). See [NOTICE.md](NOTICE.md) for clean-room design attribution to upstream MIT and Apache-2.0 projects.
