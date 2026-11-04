# Claims ledger

Generated 2026-11-04 from the repo's own README and source registry.

| Claim | Tag | Evidence |
|---|---|---|
| Profit bridge FY22-FY25 reconciling to reported PBT to the pound | Demonstrated | `outputs/bridge.xlsx`, `docs/source_registry.md` |
| All 454 figures confirmed by OCR on the cited page or by exact accounting identity | Demonstrated | `docs/source_registry.md` (status per figure) |
| Turnover -6.2% FY22-24, PBT -53.7%; FY25 turnover +11.5%, PBT +41.9% | Demonstrated | `docs/findings.md` |
| New-store appraisal: GBP 424/sq ft needed for 10% hurdle (base), GBP 677/sq ft (downside) | Demonstrated as model output; inputs are 45 labelled SOURCED/FILING_PROXY/ASSUMPTION | `docs/assumptions.md`, `outputs/store_model.xlsx` |
| Store-level economics represent Mint Velvet's actual stores | Unsupported, and README already discloses this — store data isn't public, model is illustrative | README disclaimer |
| Excel workbooks recalculate in CI and match the Python engine | Demonstrated | CI badge |
| CSV float-rounding fix (2 Nov upgrade, `_csv()` to 10dp, removes -0.0) | Demonstrated per portfolio-products-plan.md | 6 regenerated output CSVs, 1 test |

## Action
No overclaim found; the "illustrative, not Mint Velvet's actual store economics" caveat is already in the README's opening disclaimer. Confirm LibreOffice/OCR CI tests (noted as CI-only, not locally runnable) are actually green — flagged in the session state as unconfirmed by local runs.
