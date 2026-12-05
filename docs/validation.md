# Model validation

On December 5, 2026, each released workbook was converted to a separate native Google Sheet. The test changed editable cells, then reread the dependent model outputs and reconciliation ranges. The defaults were restored and read back. All tested reconciliation residuals were within 0.000001 of zero.

| Model | Input edited in Google Sheets | Base → stress result |
| --- | --- | --- |
| ExxonMobil Equity | Drivers B5, 2 → 1 | DCF **$87.39 → $71.84** per share. Balance sheet, cash flow, segment and date checks cleared. |
| ExxonMobil Equity | Base FY2027 WTI in Drivers B10, $79 → $89 | DCF **$87.39 → $88.19** per share. Other forecast-year prices stayed fixed. |
| ExxonMobil / Pioneer | Terms B27, 0% → 30% cash; Terms B28, Base → Upside synergy | Year 1 recurring EPS impact **−1.13% → +1.71%**. Sources and uses and pro forma shares reconciled. |
| Gemini | Inputs B5, Base → Downside; Construction B22, 7% → 8% | Debt stayed at **$611.21m**, minimum DSCR declined **1.45x → 0.93x**, and IDC rose **$36.96m → $42.06m**. Construction funding, tax allocation and depreciation checks cleared. |

The XOM case was also edited through the Google Sheets interface. The downside registered a $4.79bn cash-floor shortfall in FY2028. The shortfall is a liquidity signal, and the balance-sheet and cash-flow reconciliations still cleared.

The released .xlsx models also recalculate in LibreOffice. Python independently checks accounting and waterfall reconciliations, baseline and scenario values, the source cutoff dates, the commodity sensitivity grid and construction IDC. Desktop Excel execution of the Power Query and VBA modules remains a separate verification step.
