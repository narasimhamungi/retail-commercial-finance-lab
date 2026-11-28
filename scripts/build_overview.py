"""Build the one-page overview (docs/overview.pdf, docs/overview.png) from outputs/.

Every number on the page is read from the CSVs `rcfl` writes. The two-page performance review
(outputs/performance_review.pdf) stays the detailed deliverable; this page is the summary.
"""

from __future__ import annotations

from io import StringIO
from pathlib import Path

import pandas as pd
from _page import AXIS, BLUE, M, ORANGE, W, Page

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"
REPO_URL = "github.com/narasimhamungi/mint-velvet-profit-bridge"


def nature_bridge() -> pd.DataFrame:
    text = (OUT / "bridge_table.csv").read_text()
    block = text.split("# nature view")[1].split("# function view")[0]
    return pd.read_csv(StringIO(block.split("\n", 1)[1])).set_index("label")


def main() -> None:
    r = pd.read_csv(OUT / "ratios.csv").set_index("fiscal_year")
    nb = nature_bridge()
    rec = pd.read_csv(OUT / "adjusted_ebitda_reconciliation.csv")
    store = pd.read_csv(OUT / "store_model_summary.csv", index_col=0)
    mkt = pd.read_csv(OUT / "market_context.csv").set_index("fiscal_year")
    pbt = (r["pbt_margin"] * r["turnover_k"]).round()
    y0, y_low, y1 = r.index.min(), pbt.idxmin(), r.index.max()
    col = f"FY{str(y_low - 1)[2:]}->FY{str(y_low)[2:]}"
    fall = nb.loc["PBT end", col] - nb.loc["PBT start", col]
    other = nb.loc["Other operating costs: rate effect", col]
    base, down = store.loc["base"], store.loc["downside"]

    p = Page("Mint Velvet: profit bridge and new-store appraisal",
             f"Commercial finance analysis of Mint Velvet built on its filed accounts. A profit bridge from FY{str(y0)[2:]} to "
             f"FY{str(y1)[2:]} that reconciles to reported profit before tax to the pound, and an appraisal of a new store with "
             "payroll built from UK statutory rates. Both come with live-formula Excel workbooks checked against Python in CI.")
    y = p.flow(["Filed accounts\n(scanned PDFs,\nCompanies House)", "Source ledger:\nevery figure with\nits page, OCR-checked",
                "Profit bridges\nreconciled to PBT", "Ratios vs the ONS\nclothing-stores\nindex",
                "Store appraisal:\npayroll, rent,\nrates, returns", "Excel workbooks\nrecalculated in CI"], p.y0)
    y = p.tiles([(f"{pbt[y_low] / pbt[y0] - 1:+.1%}", f"PBT FY{str(y0)[2:]} to FY{str(y_low)[2:]}, on turnover\n"
                  f"{r.loc[y_low, 'turnover_k'] / r.loc[y0, 'turnover_k'] - 1:+.1%}"),
                 (f"{other / fall:.0%}", f"of the FY{str(y_low)[2:]} profit fall from the\n'other operating costs' pool"),
                 (f"£{base['break_even_density']:,.0f}", "sales per sq ft a new store\nneeds to clear a 10% hurdle"),
                 (f"£{rec['difference_k'].abs().max():,.0f}", "gap between rebuilt and\nreported adjusted EBITDA")], y + 5)

    # chart 1: turnover and PBT indexed
    a1 = p.chart(M + 8, y + 13, 78, 38, f"Turnover and PBT, indexed to FY{str(y0)[2:]} = 100")
    yrs = [f"FY{str(v)[2:]}" for v in r.index]
    a1.plot(yrs, r["turnover_k"] / r["turnover_k"].iloc[0] * 100, color=BLUE, lw=2, marker="o", ms=3, label="turnover")
    a1.plot(yrs, pbt / pbt.iloc[0] * 100, color=ORANGE, lw=2, marker="o", ms=3, label="profit before tax")
    a1.axhline(100, color=AXIS, lw=0.6)
    a1.legend(fontsize=6.2, frameon=False, loc="lower left")

    # chart 2: bridge for the worst year
    a2 = p.chart(118, y + 13, W - M - 118, 38, f"PBT bridge {col.replace('->', ' to ')} (£m)")
    steps = [(k, v) for k, v in nb[col].items() if k not in ("PBT start", "PBT end")]
    short = {"Sales effect (at prior-year contribution rate)": "Sales", "Other operating costs: rate effect": "Other costs",
             "Staff costs": "Staff", "Operating lease rentals": "Rent", "Depreciation, amortisation, impairment": "D&A",
             "Exchange differences": "FX", "Other operating income": "Other inc.", "Net finance income": "Finance"}
    run = nb.loc["PBT start", col]
    a2.bar(0, run / 1e3, color="#666666", width=0.6)
    for i, (k, v) in enumerate(steps, start=1):
        a2.bar(i, v / 1e3, bottom=run / 1e3, color=BLUE if v >= 0 else ORANGE, width=0.6)
        run += v
    a2.bar(len(steps) + 1, nb.loc["PBT end", col] / 1e3, color="#666666", width=0.6)
    a2.set_xticks(range(len(steps) + 2), ["Start"] + [short.get(k, k) for k, _ in steps] + ["End"], fontsize=5.6, rotation=45,
                  ha="right")

    # chart 3: cost ratios
    y2 = y + 13 + 38 + 17
    a3 = p.chart(M + 8, y2, 78, 34, "Cost ratios, % of turnover")
    a3.plot(yrs, r["other_cost_pct_sales"] * 100, color=ORANGE, lw=2, marker="o", ms=3, label="other operating costs")
    a3.plot(yrs, r["staff_pct_sales"] * 100, color=BLUE, lw=2, marker="o", ms=3, label="staff costs")
    a3.legend(fontsize=6.1, frameon=False, loc="center right")
    a3.set_ylim(0, 85)

    # chart 4: store appraisal
    a4 = p.chart(118, y2, W - M - 118, 34, "New 1,700 sq ft store: break-even £ per sq ft", grid="x")
    for i, (lab, row) in enumerate((("Downside costs", down), ("Base costs", base))):
        a4.barh(i, row["break_even_density"], color=ORANGE if i == 0 else BLUE, height=0.5)
        a4.text(row["break_even_density"] + 10, i, f"£{row['break_even_density']:,.0f}", va="center", fontsize=6.3)
    a4.set_yticks([0, 1], ["Downside costs", "Base costs"], fontsize=6.4)
    a4.set_xlim(0, down["break_even_density"] * 1.25)
    a4.tick_params(axis="y", length=0)
    a4.spines["left"].set_visible(False)
    y3 = y2 + 34 + 11

    rel = mkt["relative_to_clothing_stores_ppt"]
    p.heading("What the numbers say", M, y3, size=9.5)
    end = p.bullets([
        f"Each pound of lost sales cost about two pounds of operating profit: turnover fell "
        f"{-(r.loc[y_low, 'turnover_k'] / r.loc[y0, 'turnover_k'] - 1):.1%} from FY{str(y0)[2:]} to FY{str(y_low)[2:]} and PBT "
        f"{-(pbt[y_low] / pbt[y0] - 1):.1%}. FY{str(y1)[2:]} recovered: turnover {r.loc[y1, 'revenue_growth']:+.1%}, PBT "
        f"{pbt[y1] / pbt[y1 - 1] - 1:+.1%}.",
        f"The 'other operating costs' pool, not payroll or rent, drove the fall: it went from "
        f"{r.loc[y0, 'other_cost_pct_sales']:.1%} to {r.loc[y_low, 'other_cost_pct_sales']:.1%} of turnover. The filings do not "
        "split it further.",
        f"Against the ONS clothing-stores index, turnover growth ran {rel.iloc[1]:+.1f}, {rel.iloc[2]:+.1f} and "
        f"{rel.iloc[3]:+.1f} points in FY{str(r.index[1])[2:]}-FY{str(y1)[2:]}.",
        f"A new store needs £{base['break_even_density']:,.0f} per sq ft a year under base costs and "
        f"£{down['break_even_density']:,.0f} under downside costs. The store model is illustrative: Mint Velvet's store data "
        "is not public.",
    ], y3 + 6.5, width=130, size=7.2)
    p.footer("Data: Sabre Retail Fashion Limited (07920155) filed accounts FY22-FY25, Companies House; ONS Retail Sales Index. "
             "Independent analysis, not affiliated with or endorsed by Mint Velvet. Detailed two-page review: "
             f"outputs/performance_review.pdf. Built by scripts/build_overview.py. {REPO_URL}", end)
    p.save(ROOT / "docs")


if __name__ == "__main__":
    main()
