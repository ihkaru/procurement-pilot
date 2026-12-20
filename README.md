# procurement-pilot

**100% keyless, universal procurement Agent Skill** (`SKILL.md` open standard) for finding any goods or services provider at a fair, need-matched price — with **zero API keys, zero paid accounts, zero logins, and zero third-party Python dependencies**.

Built by synthesizing the strongest, empirically tested patterns from permissively licensed procurement agent skills (see [NOTICE.md](NOTICE.md)), adapted for both **global** and **Indonesia (`IDR`, PPN, local marketplaces, official warranties, public vetting)** workflows.

---

## Why `procurement-pilot`?

| Feature | Source Pattern | What It Solves |
|---|---|---|
| **Kraljic-scaled depth** | `emircbngl/claude-procurement-skill` (MIT) | Scales effort to stakes — doesn't over-engineer a USB cable or under-engineer an office server contract. |
| **8-tier fair-price discovery & 3-quote rule** | `emircbngl/claude-procurement-skill` (MIT) | Looks past MSRP across MSRP / street / net / refurb / used / gray market / bundle / trade-in from ≥3 independent channels. |
| **SKU-price integrity guardrail** | `WeiyuZheng-CN/dsh-ecom-price` (MIT) | Prevents falling for list-page "starting from" prices belonging to smaller variants or accessories. |
| **Spec-first conformance gating** | Universal procurement practice | Defines vendor-neutral requirements and scores `Pass / Fail / Partial / Unknown` before ranking by price — unknowns stay `unknown`. |
| **Hard pre-scoring quality gates** | `Maxbase91/procurement-skills` (MIT) | Refuses to send underspecified RFQs or score bids with post-hoc/unweighted criteria. |
| **Keyless public vendor vetting** | `Maxbase91/procurement-skills` (MIT) | Checks free public registries/sanctions (OFAC/EU/UK/UN/VIES + Indonesia AHU/OSS/NPWP/PKP/official-dealer signals). |
| **Untrusted-input hygiene** | `Maxbase91/procurement-skills` (MIT) | Treats vendor PDFs, emails, and listings as untrusted data to block prompt injection. |
| **Structured schema, evals & validator** | `procurement-office/procurement-skills` (Apache-2.0) | Ships `output.schema.json`, 4-type `eval_cases.json`, governance sections, and deterministic `validate_skill.py`. |
| **Option-space & criteria cache** | `emircbngl/claude-procurement-skill` (MIT) | Tests `buy / refurb / rent / subscribe / build / repair` before buying new; caches stable criteria (never prices). |
| **Negotiation playbook & BAFO** | `emircbngl` + `procurement-office` + `Maxbase91` | 8 negotiation levers, BATNA, channel negotiability, cooling-off pause, and pre-signature contract red-flags. |
| **Deterministic TCO & vendor audit CLIs** | Original + `Maxbase91` patterns (Python stdlib) | `scripts/tco_calc.py` (risk-adjusted scoring + `<5%` near-tie flag) and `scripts/vendor_audit.py` (duplicate/cover-bid, free-email, NPWP/IBAN Mod-97, offline fuzzy watchlist). |

---

## Install

Copy `skills/procurement-pilot/` into your agent's skills directory:

```bash
# Generic / Codex / Antigravity / .agents standard
cp -r skills/procurement-pilot ~/.agents/skills/

# Claude Code
cp -r skills/procurement-pilot ~/.claude/skills/
```

No `.env`, no API keys, no `pip install` required. Pairs with whatever web search/fetch tool your agent already provides (or any keyless search MCP such as `open-webSearch` / `sharp-search`).

---

## Repository Layout

```text
skills/procurement-pilot/
├── SKILL.md                         # Lean orchestration entrypoint (progressive disclosure)
├── references/
│   ├── kraljic-and-modes.md         # B2C / Freelance / B2B modes + Kraljic depth + hard gates
│   ├── option-space-and-cache.md    # Buy/refurb/rent/subscribe/build/repair + criteria-only cache
│   ├── spec-and-conformance.md      # Vendor-neutral spec + Pass/Fail/Partial/Unknown matrix
│   ├── price-discovery-and-sku.md   # 8-tier fair price + 3-quote rule + anti-"starting-from" audit
│   ├── tco-and-risk.md              # Landed-cost TCO + dual-axis risk + adversarial verify + pre-mortem
│   ├── vendor-vetting.md            # Free keyless vendor verification (Global + Indonesia)
│   ├── regional-profiles.md         # Indonesia (IDR) & Global sourcing channels/tax notes
│   ├── negotiation-and-redflags.md  # 8 levers, BAFO, BATNA, cooling-off pause & contract red-flags
│   └── untrusted-input-and-rfq.md   # Prompt-injection hygiene + RFQ / outreach templates
└── assets/
    ├── output.schema.json           # Machine-readable decision memo contract
    └── sample-output.json           # Example output grounded in a real Dec 2026 Indonesia test
scripts/
├── validate_skill.py                # Deterministic structural, link & keyless validator (--json)
├── tco_calc.py                      # Deterministic TCO, risk-adjusted scoring & near-tie CLI (--json)
└── vendor_audit.py                  # Offline duplicate-bid, NPWP/IBAN & fuzzy watchlist auditor (--json)
evals/eval_cases.json                # 4 mandatory eval types
tests/test_procurement_pilot.py      # Hermetic stdlib unit tests
```

---

## Deterministic CLI Tools (Python 3.10+ Stdlib Only)

### 1. Validate the skill
```bash
python3 scripts/validate_skill.py --skill-dir skills/procurement-pilot
python3 scripts/validate_skill.py --skill-dir skills/procurement-pilot --json
```

### 2. Calculate landed-cost TCO & weighted scores (no LLM math drift)
```bash
python3 scripts/tco_calc.py --input path/to/candidates.json --json
```

### 3. Audit vendor submissions offline (zero API keys)
```bash
python3 scripts/vendor_audit.py --input path/to/vendors.json --mode B2B --json
```

### 4. Run unit tests
```bash
python3 -m unittest discover -s tests -v
```

---

## Empirical Field Notes (December 2026)

When benchmarked live against an Indonesian sourcing task (*14" work laptop, 16GB RAM, 512GB SSD, official Indonesia warranty, budget ≤ IDR 15,000,000*):

- Conformance + budget gating immediately disqualified business flagships exceeding budget (ThinkPad E14: IDR 23–30M; HP ProBook 4 G1i/G2i: IDR 21–26M; Zenbook 14 OLED: IDR 16.5–25.5M).
- Shortlisted in-budget options with official channels: Acer Swift Lite 14 (IDR 10–14.5M), ASUS Vivobook 14 (IDR 11–12.8M), Lenovo IdeaPad Slim 3 14 (IDR 10.5–12.5M), and TECNO Megabook T14 AIR (IDR 9.5–10M).
- External connector reality check: `omkarcloud/shopee-scraper` successfully returned live Indonesia Official Store & Flash Sale IDR data without keys (though not arbitrary keyword live prices), while `wakataw/pyproc` failed live due to SPSE/Inaproc `SPSE_SESSION` cookie changes — confirming why `procurement-pilot` keeps sourcing methodology decoupled from fragile site scrapers.

---

## License

MIT — see [LICENSE](LICENSE) and [NOTICE.md](NOTICE.md).
