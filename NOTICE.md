# Attribution & Notice

`procurement-pilot` is an original, clean-room synthesis of verified best practices from open-source procurement agent skills. No code or prose is copied verbatim from unlicensed repositories.

## Referenced Permissively Licensed Projects

| Project | License | Design Ideas Adapted |
|---|---|---|
| [emircbngl/claude-procurement-skill](https://github.com/emircbngl/claude-procurement-skill) | MIT | Kraljic-driven depth scaling, 8-tier fair-price discovery, 3-quote rule, landed-cost TCO, adversarial verification of high-stakes claims, per-dimension confidence scoring, pre-mortem, lifecycle checklist, progressive domain packs. |
| [procurement-office/procurement-skills](https://github.com/procurement-office/procurement-skills) | Apache-2.0 | Standard governance sections (`Assumptions & Boundaries`, `Known Failure Modes`, `Escalation Triggers`, `Confidence Definition`, `Human-in-the-Loop Protocol`), structured JSON output schema, deterministic skill validator, 4-type eval cases. |
| [Maxbase91/procurement-skills](https://github.com/Maxbase91/procurement-skills) | MIT | Hard pre-scoring quality gates (no unweighted scoring, no underspecified RFQs), dual-axis risk + business impact severity, free public sanctions/registry vetting model, untrusted-input prompt-injection hygiene. |
| [WeiyuZheng-CN/dsh-ecom-price](https://github.com/WeiyuZheng-CN/dsh-ecom-price) | MIT | SKU-price integrity audit guardrail (reject list-page / "starting from" lowest-variant prices until exact SKU, unit, quantity, and tax are confirmed). |

## License Hygiene Note

This repository also applies widely established, vendor-neutral procurement engineering principles (capability specs before vendor search, `Pass / Fail / Partial / Unknown` conformance gating, keeping unknowns explicit rather than guessed, and separating sourcing methodology from regional marketplaces). Every file in this repository is authored originally under the MIT License.
