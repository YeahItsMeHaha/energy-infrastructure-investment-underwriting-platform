# Methodology and review map

Amounts are nominal USD millions unless specified. Workbook labels distinguish source figures, analyst drivers and calculated cells. Every model includes a source register and a review tab.

## Model A

Historical cash and balance-sheet values reconcile to ExxonMobil's two filings. The cash-flow section combines the detailed filed noncash items into a reconciliation line. Forecasts use a revenue and EBIT margin bridge, D&A as a percentage of opening net PP&E, tax on positive earnings, working capital ratios calibrated to FY2024 and scheduled debt repayment at an opening-balance interest rate. Cash from operations and financing roll into ending cash. Available cash caps buybacks, and repurchases reduce ending common shares at the historical price. A cash-floor residual is a funding alert rather than a financing plug.

Unlevered cash flow uses EBIT after modeled cash tax, D&A, cash PP&E and advances/investments, and the operating working-capital movement. The Gordon terminal value uses normalized reinvestment of 20% of NOPAT. Enterprise value includes affiliate-earnings capture in the operating proxy. The common-equity bridge subtracts gross debt and book NCI and adds unrestricted cash. The peer EV bridge uses market capitalization plus debt plus book NCI less cash. EBITDA proxy is pretax income plus booked interest and depreciation and depletion, before adjustments for unusual items. There is no segment-level production or commodity forward curve.

Review **Statements!D59** against **Actuals**, **DCF!B31** against the center of the **DCF** WACC/g grid, and **Comps!B12:B13** against the raw peer multiples.

## Model B

Announcement offer price divided by exchange ratio gives the modeled share issuance reference price. Announced dollar values and the reference price are rounded, which explains the difference between the modeled issuance and the actual 545m closing shares. Legacy target debt is assumed and already reflected in standalone target earnings. On the blended cash leg, debt is raised and the balance comes from existing cash. Recurring dilution includes lost cash yield on the purchase cash leg, modeled incremental book depreciation and tax. Integration and fees appear in the all-in bridge. This is a full-period EPS simulation and excludes effects such as purchase-date timing, historical EPS weighted shares changes beyond new issuance, GAAP debt fair-value accretion and share repurchase plans. Hess and Marathon use sourced FY2023 financials as a retrospective denominator. Endeavor contributes disclosed EV.

The sponsor LBO starts with debt as a multiple of standalone target EBITDA. It calculates interest on opening debt, funds recurring capex and modeled cash tax, then repays mandatory principal and sweeps surplus cash. Remaining cash and debt enter exit equity value. That simplified counterfactual omits working-capital swings, debt tranches and dividend recaps.

Review **Sources Uses!B8** and **B13**, recurring EPS in **Accretion!B17**, and Year 1 **Sensitivity** at 0% cash and $2bn synergy.

## Model C

The operating model derives net PV production from MW, hours, case capacity factor, degradation and curtailment. Charged PV energy is capped by daily design cycles, facility MWh and availability, with round-trip losses charged against delivered volume. Energy and availability are separately priced, with no hourly revenue optimization. Annual CFADS is project EBITDA after unlevered cash taxes and maintaining/augmenting the asset. Tax-credit proceeds enter the equity cash flows after the operating waterfall. The model does not run a detailed tax equity partnership or ITC tax-basis model.

Senior opening debt is the smallest of discounted annual service capacity at target DSCR, PV of loan-life CFADS divided by minimum LLCR and max gearing times installed capex. Annual permissible debt service is scaled to selected opening debt. Interest is paid on opening debt. Remaining service amortizes principal. The base debt is set from base CFADS and stays fixed for operating case stresses. The waterfall tracks a forward six-month DSRA, releases excess reserves, traps distributions below the lock-up threshold and calculates required sponsor support for remaining service deficits. The refinancing sensitivity recomputes operating tax on incremental tariff revenue and re-underwrites debt at each tariff/rate combination. Construction exposure, tax equity waterfall, merchant tail and hourly operational guarantees are outside scope.

Review **Sizing!B25:B31**, **Waterfall!B43:B50**, and the Year 12 augmentation and reserve movements. See **Checks** for funding, outstanding principal, reserve and cash-allocation reconciliation.

## Reproducibility

`data/` is the input snapshot. `src/workbooks.py` and the three case definition modules produce the editable Excel sheets. `src/validation.py` independently recomputes key values from source data and validates the cached baseline. The automated tests exercise lower/upside cases and cash financing with a second spreadsheet engine when LibreOffice is available. `src/dashboard.py` creates the SQL data mart, market chart and CSV export. `src/reports.py` creates two Word documents plus GitHub-readable research and transaction files. `src/committee.mjs` uses the Codex Artifact Tool runtime for editable PowerPoint export. All outputs are generated from a documented historical case snapshot.
