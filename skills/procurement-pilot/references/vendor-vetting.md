# Keyless Vendor Vetting

All checks below use **free, public, zero-API-key sources**. Treat them as **screening decision-support**, not formal legal, tax, or compliance certification.

## 1. Universal Trust & Legitimacy Checks (Any Region)

| Check | What to Look For | Red Flag |
|---|---|---|
| **Official / Authorized Status** | Listed on OEM's official "Where to Buy" / partner directory, or Official Store badge on major marketplace. | Claims "official warranty" while absent from OEM list and far below street price. |
| **Identity Consistency** | Legal entity name, domain, physical address, and invoice entity match. | Free email (`gmail`/`yahoo`) for large B2B quotes; mismatched payee name vs company name. |
| **Reputation & Dispute Signals** | Independent reviews outside vendor site, complaint boards, forum threads, recent negative spikes. | Only cherry-picked testimonials, brand-new domain demanding wire prepay, repeated non-delivery reports. |
| **Return, Warranty & Invoice** | Clear written refund window, claim location, invoice/receipt availability, payment protection (escrow/marketplace/PO). | "No returns, transfer only, warranty via chat." |
| **Data/Duplicate Sanity** | Distinct contact/address/bank details across competing bids. | Multiple "independent" quotes sharing phone, address, or metadata (cover bidding). |

## 2. Global Public Sanctions & Registry Sources (Free, No Key)

Use `WebFetch` / `WebSearch` where relevant for cross-border or enterprise vendors:
- **US OFAC SDN List**: `https://www.treasury.gov/ofac/downloads/sdn.xml`
- **EU Consolidated Sanctions List**: `https://webgate.ec.europa.eu/fsd/fsf`
- **UK Sanctions List**: `https://www.gov.uk/government/publications/the-uk-sanctions-list`
- **UN Security Council Consolidated List**: `https://main.un.org/securitycouncil/en/content/un-sc-consolidated-list`
- **EU VAT (VIES REST)**: `https://ec.europa.eu/taxation_customs/vies/rest-api/check-vat-number`
- **UK VAT (HMRC free read endpoint)**: `https://api.service.hmrc.gov.uk/organisations/vat/check-vat-number/lookup/{vat-number}`

*Note:* If an endpoint fails, rate-limits, or requires manual browser verification, mark the check `unverified` — do not report "clean".

## 3. Indonesia-Specific Keyless Signals

For Indonesian B2B / SME / high-value purchases:
- **Legal Entity & Registration**: Request/verify `PT` / `CV` legal name, `NIB` (OSS), and public search against `ahu.go.id` (entity existence) or official company announcements.
- **Tax Compliance**: Ask whether vendor is `PKP` (can issue `Faktur Pajak` / `e-Faktur` with `PPN`) and confirm `NPWP` name matches bank account / invoice payee.
- **Authorized Distributor / Official Store**: Cross-check OEM Indonesia sites (e.g., ASUS/Lenovo/Acer/HP Indonesia partner pages), `DatascripMall`, `Erafone/Eraspace`, `Bhinneka`, and Official Stores (`Mall`) on Tokopedia/Shopee/Blibli.
- **Public Procurement Track Record (Government/Enterprise)**: Search public LPSE / SPSE / Inaproc announcements via web search to verify whether a vendor has completed comparable contracts. *(Note: do not rely on brittle unmaintained scrapers if session cookies change; report `unverified` if inaccessible.)*
- **Escrow / Payment Safety**: Prefer marketplace escrow (`Rekber` resmi), corporate invoice/PO with Net terms, or milestone payments (e.g., 30% DP / 40% staging / 30% BAST) over 100% upfront personal transfer.
