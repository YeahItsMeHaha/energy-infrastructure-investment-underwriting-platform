# Excel refresh and review

The three released .xlsx models open independently and recalculate when a blue input changes.

## Power Query

Use Data → Get Data → Launch Power Query Editor in desktop Excel. Create a text parameter named FredCsvPath with the absolute path to the repository's data/market_daily.csv. In a blank query, paste [MarketMonthly.pq](MarketMonthly.pq) in Advanced Editor and load the result to a new sheet. The last row must match the December 2024 values in the [dashboard](../docs/index.html). Missing holiday observations are excluded per series, so daily counts can differ. For a SQL comparison, generate build/market.sqlite using the dashboard command and query the market_monthly view.

## VBA

Save a copy of any released model as .xlsm. In the Visual Basic editor, import [UnderwritingReview.bas](UnderwritingReview.bas) and run ExportCheckedOverview. It recalculates the open workbook, stops on a failed accounting or waterfall reconciliation, and prompts for a destination for the one-page PDF. The macro only exports the Overview worksheet. Use Excel's ordinary macro controls for files you trust.

The M and VBA sources are supplied separately for review and import. The release was recalculated with LibreOffice and validated with Python. The Power Query and VBA add-ins still require execution in desktop Excel.
