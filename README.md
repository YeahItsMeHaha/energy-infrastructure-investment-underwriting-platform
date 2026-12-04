# Energy & Infrastructure Investment Underwriting Platform

An Excel-first investment portfolio that connects three underwriting decisions to financial statements, cash flows and public evidence. Download a workbook, change a blue assumption, and follow the editable formulas from the source input to the conclusion.

| Case | Decision at modeled terms | Start here |
| --- | --- | --- |
| **ExxonMobil equity** | Watchlist at the historical **$107.57** reference. The base DCF implies **$115.48**, while trading peers imply **$95.96–$109.07**. | [Excel workbook](models/A_ExxonMobil_Equity.xlsx) · [Research report](research/Equity_Research_ExxonMobil.md) |
| **ExxonMobil / Pioneer** | **1.1% recurring Year 1 EPS dilution** at the all-stock mix and modeled synergy ramp. The historical transaction closed in May 2024. | [Excel workbook](models/B_Exxon_Pioneer_Merger.xlsx) · [Transaction analysis](research/Transaction_Analysis_Exxon_Pioneer.md) |
| **Gemini Solar + Storage** | Defer under modeled terms. **$611m** of senior debt clears base sizing, but downside DSCR is **0.93x** and base sponsor IRR **7.5%** falls below the 10% hurdle. | [Excel workbook](models/C_Gemini_Project_Finance.xlsx) · [Credit memo](research/Credit_Memo_Gemini.md) |

[Capital Markets Dashboard](https://yeahitsmehaha.github.io/energy-infrastructure-investment-underwriting-platform/) · [Investment Committee PowerPoint](research/Investment_Committee.pptx) · [Source register](data/sources.json)

## Nine pieces of work

| Deliverable | Evidence |
| --- | --- |
| Equity Research Report | [Word](research/Equity_Research_ExxonMobil.docx) · [GitHub preview](research/Equity_Research_ExxonMobil.md). Historical margins, cash flow, catalysts, risk and valuation stance. |
| Integrated Three-Statement Model | [Model A](models/A_ExxonMobil_Equity.xlsx) › **Statements**, **Drivers**, **Checks**. FY2022–24 actuals and linked FY2025–29 forecast. |
| DCF & Comparable Valuation | [Model A](models/A_ExxonMobil_Equity.xlsx) › **DCF**, **Comps**. WACC/g sensitivity and EV/EBITDA and P/E checks against Chevron and ConocoPhillips. |
| M&A Accretion / Dilution Model | [Model B](models/B_Exxon_Pioneer_Merger.xlsx) › **Sources Uses**, **Accretion**, **Sensitivity**. Purchase accounting, recurring vs. one-time impacts, precedents and a separate sponsor LBO case. |
| Capital Markets Dashboard | [Live dashboard](https://yeahitsmehaha.github.io/energy-infrastructure-investment-underwriting-platform/) · [HTML](docs/index.html) · [SQL](src/market.sql). WTI, Henry Hub and Treasury data, period controls, CSV export and statsmodels OLS with HAC intervals. |
| Project Finance Excel Model | [Model C](models/C_Gemini_Project_Finance.xlsx) › **Inputs**, **Operations**, **Waterfall**. Contracted energy/capacity, CFADS, reserve funding, distribution lockup and sponsor returns. |
| Debt Capacity & Sculpting Model | [Model C](models/C_Gemini_Project_Finance.xlsx) › **Sizing**, **Sensitivity**. DSCR, LLCR and gearing caps; active operating scenarios on one fixed senior debt profile. |
| Investment / Credit Memorandum | [Word](research/Credit_Memo_Gemini.docx) · [GitHub preview](research/Credit_Memo_Gemini.md). Coverage, structural limitations, conditions and diligence. |
| Investment Committee Presentation | [PowerPoint](research/Investment_Committee.pptx). Seven editable slides with chart data, committee decisions and source notes. |

## Reproduce

Excel does not require Python, internet access or macros to calculate the models. Use desktop Excel for the best rendering. Each worksheet marked **Checks** exposes reconciliations.

In Model A change **Drivers!B5**. In Model B change **Terms!B28** for synergies and **Terms!B27** for the cash share. In Model C change **Inputs!B5** to stress operations while preserving the base debt schedule. Case IDs are 1 Downside, 2 Base and 3 Upside.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest -q
python -m src.validation --result /tmp/underwriting-metrics.json
python -m src.dashboard
python -m src.reports /tmp/underwriting-metrics.json
```

Run `python -m src.workbooks` with LibreOffice `soffice` on PATH to rebuild the release Excel files with recalculated formula caches. Use `--no-cache` to build formulas for recalculation when Excel opens. Generate a fully offline dashboard with `python -m src.dashboard --offline --output build/markets.html`. The standard dashboard loads Plotly from its public CDN.

The Excel generator writes native formulas with XlsxWriter. Python uses openpyxl to inspect the results, NumPy and SciPy to recompute underwriting metrics, pandas to ingest FRED, SQLite for time-window aggregation, statsmodels for market co-movement, and Plotly for the interactive dashboard. The [Power Query and VBA sources](excel/) provide importable market-data and review workflows. They require desktop Excel to run.

## Data and model scope

- **Equity:** FY2022–24 SEC financials, FY2024 peer filings, and 31 Dec 2024 historical closes. Fiscal filings post-date the reference close. This is a retrospective scenario, with simplified accounting schedules and two trading peers.
- **M&A:** Disclosed consideration and deal chronology with FY2023 standalone earnings. Financing mix, synergy realization, generic PP&E depreciation and sponsor terms are modeled. The retrospective FY2023 precedent multiples have different announcement dates.
- **Gemini:** Public sponsor disclosures support asset location, capacities, commissioning and PPA term. Tariffs, costs, rates, tax-credit proceeds and senior debt are modeled. Actual disclosed financing combined multiple credit facilities and tax equity.
- **Markets:** FRED snapshot for 2020–24. SQL averages available observations by series and month and never fills missing holidays. Regression uses percentage changes in positive monthly commodity price averages and basis-point changes in Treasury yields.

[Methodology and review map](docs/methodology.md) · [Source register and model inputs](data/)
