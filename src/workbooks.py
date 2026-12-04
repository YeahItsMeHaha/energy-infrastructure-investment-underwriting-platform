"""Excel formula definitions shared by the Office export backends."""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
INPUTS = json.loads((DATA / "assumptions.json").read_text())
SOURCES = json.loads((DATA / "sources.json").read_text())
CASES = ["Downside", "Base", "Upside"]


def rows(file):
    with (DATA / file).open(newline="") as stream:
        return list(csv.DictReader(stream))


def col(index):
    number = index + 1
    letters = ""
    while number:
        number, remainder = divmod(number - 1, 26)
        letters = chr(65 + remainder) + letters
    return letters


class Book:
    def __init__(self):
        self.sheets = {}

    def tab(self, name, title, subtitle, headings):
        sheet = self.sheets[name] = {}
        self.put(sheet, "A1", title, "title")
        self.put(sheet, "A2", subtitle, "sub")
        for i, heading in enumerate(headings):
            self.put(sheet, f"{col(i)}4", heading, "head")
        return sheet

    @staticmethod
    def put(sheet, cell, value, style="num"):
        sheet[cell] = [value, style]

    def line(self, sheet, number, label, value, style="num", note=None):
        self.put(sheet, f"A{number}", label, "label")
        self.put(sheet, f"B{number}", value, style)
        if note:
            self.put(sheet, f"C{number}", note, "text")

    def source_tab(self, keys):
        sheet = self.tab("Sources", "Source register", "Filing and market evidence used in this workbook", ["ID", "Publication", "Link", "Scope"])
        for i, key in enumerate(keys, 5):
            for j, value in enumerate((key, *SOURCES[key])):
                self.put(sheet, f"{col(j)}{i}", value, "text")


def eq_book():
    b = Book()
    a = INPUTS["equity"]
    cover = b.tab("Overview", "EXXONMOBIL  /  EQUITY RESEARCH", "FY2024 historical valuation exercise • USD millions except per share", ["Valuation summary", "Result", "Interpretation"])
    ass = b.tab("Drivers", "Forecast drivers", "Select 1 Downside, 2 Base or 3 Upside in B5 • Blue cells can be edited", ["Assumption", *range(2025, 2030)])
    s = b.tab("Statements", "Integrated financial statements", "USD millions • Period-end cash includes restricted cash • 2025–29 are modeled", ["Financial statement", *range(2022, 2030)])
    d = b.tab("DCF", "Unlevered cash flow valuation", "Year-end discounting • Enterprise-to-common-equity bridge", ["Cash flow and valuation", *range(2025, 2030)])
    p = b.tab("Comps", "Trading comparables", "31 Dec 2024 unadjusted prices × fiscal year-end shares • Two public comparators", ["Ticker", "Close", "Shares (m)", "Market cap", "Debt", "Cash", "NCI", "EV", "EBITDA proxy", "EV / EBITDA", "P/E", "Common NI"])
    chk = b.tab("Checks", "Statement reconciliations", "All dollar differences should equal zero • EPS difference allows rounding", ["Control", *range(2022, 2030)])
    raw = b.tab("Actuals", "Reported ExxonMobil line items", "XOM24 consolidated statements and EPS note • XOM23 supplies FY2022 balance sheet", ["SEC line item / aggregation", 2022, 2023, 2024])
    actuals = rows("xom_actuals.csv")
    j = {}
    for i, key in enumerate(list(actuals[0])[1:], 5):
        j[key] = i
        b.put(raw, f"A{i}", key.replace("_", " "), "label")
        for k, record in enumerate(actuals, 1):
            b.put(raw, f"{col(k)}{i}", float(record[key]), "fact")

    b.line(ass, 5, "Scenario ID", 2, "int_input")
    for start, label, key in [(7, "Operating sales growth", "growth"), (12, "EBIT / sales", "margin"), (17, "Cash reinvestment / sales", "capex")]:
        for row, name in enumerate([label, *CASES], start):
            b.put(ass, f"A{row}", name, "label")
        for k in range(1, 6):
            c = col(k)
            b.put(ass, f"{c}{start}", f"=CHOOSE($B$5,{c}{start+1},{c}{start+2},{c}{start+3})", "pct")
            for i, case in enumerate(a[key]):
                b.put(ass, f"{c}{start+i+1}", case[k-1], "pct_input")
    for row, label, key, style in [
        (22, "D&A / opening PP&E", "da_rate", "pct"), (23, "Tax rate", "tax", "pct"),
        (24, "Interest / opening debt", "debt_cost", "pct"), (25, "Annual debt repayment", "debt_paydown", "num"),
        (26, "NCI earnings payout", "nci_payout", "pct"), (27, "Common dividend growth", "dividend_growth", "pct"),
        (28, "Annual repurchase budget", "target_buyback", "num"), (29, "Cash floor incl. restricted", "cash_floor", "num"),
        (30, "Levered beta assumption", "beta", "num"), (31, "Equity risk premium assumption", "erp", "pct"),
        (32, "Perpetuity growth", "terminal_growth", "pct"), (33, "XOM reference close", "close", "price"),
        (34, "XOM period-end shares (m)", "period_end_shares", "num")
    ]:
        b.line(ass, row, label, a[key], style + ("_input" if row < 33 else "_fact"))
    fred = rows("market_daily.csv")
    rf = next(float(x["DGS10"]) / 100 for x in fred if x["observation_date"] == "2024-12-31")
    b.line(ass, 35, "10-year Treasury (31 Dec 2024)", rf, "pct_fact")
    b.line(ass, 36, "Receivable / sales", "=Statements!D25/Statements!D6", "pct")
    b.line(ass, 37, "Inventory / sales", "=Statements!D26/Statements!D6", "pct")
    b.line(ass, 38, "Payables / sales", "=Statements!D32/Statements!D6", "pct")
    b.line(ass, 39, "NCI income / consolidated NI", "=Statements!D18/Statements!D17", "pct")
    b.line(ass, 40, "Active case", '=CHOOSE(B5,"Downside","Base","Upside")', "text")
    b.line(ass, 41, "Buyback execution price", "=B33", "price")
    b.line(ass, 42, "Terminal reinvestment / NOPAT", 0.20, "pct_input", "Implicit terminal ROIC is g / reinvestment rate.")
    statement_labels = {
        5:"INCOME STATEMENT",6:"Sales and operating revenue",7:"Equity affiliate income",8:"Other income",
        9:"Total revenue and other income",10:"Cash costs and deductions",11:"EBITDA proxy",12:"D&A and depletion",
        13:"EBIT proxy",14:"Interest expense",15:"Pretax income",16:"Income taxes",17:"Consolidated net income",
        18:"Income attributable to NCI",19:"Common net income",20:"Diluted share proxy (millions)",21:"Diluted EPS proxy",
        22:"BALANCE SHEET",23:"Unrestricted cash",24:"Restricted cash",25:"Receivables",26:"Inventory",27:"Other current assets",
        28:"Investments and long-term receivables",29:"Net PP&E",30:"Other non-current assets",31:"Assets",32:"Payables and accruals",
        33:"Income taxes payable",34:"Short- and long-term debt",35:"Other long-term liabilities",36:"Liabilities",
        37:"Common equity",38:"Noncontrolling equity",39:"Liabilities and equity",40:"Operating working capital",
        41:"CASH FLOW STATEMENT",42:"Opening cash incl. restricted",43:"Consolidated net income",44:"D&A addback",
        45:"Working capital cash impact",46:"Other CFO / noncash adjustments",47:"Cash from operations",
        48:"Cash reinvestment (PP&E + advances)",49:"Other investing flows",50:"Cash from investing",51:"Net debt issuance (repayment)",
        52:"Common dividends",53:"NCI dividends",54:"Repurchases",55:"Other financing flows",56:"Cash from financing",
        57:"FX impact",58:"Closing cash incl. restricted",59:"Cash flow after reinvestment",60:"EBIT / operating sales",
        61:"Cash from operations / sales",62:"Net debt / EBITDA proxy",63:"Floor shortfall after limiting buybacks",
        64:"PP&E additions",65:"Cash investment in unconsolidated assets",66:"Ending common shares (millions)"
    }
    for row, label in statement_labels.items():
        b.put(s, f"A{row}", label, "head" if row in (5,22,41) else "label")
    historical = {6:"sales",7:"affiliate_income",8:"other_income",12:"da",14:"interest",16:"income_tax",18:"nci_income",20:"wa_shares",
                  23:"cash",24:"restricted_cash",25:"ar",26:"inventory",27:"other_ca",28:"investments",29:"ppe",30:"other_assets",
                  32:"ap",33:"income_tax_payable",35:"other_lt",37:"common_equity",38:"nci_equity",42:"cash_open",
                  47:"cfo",50:"cfi",51:"net_debt_flow",52:"dividend",53:"nci_dividend",54:"buyback",56:"cff",57:"fx",58:"cash_close"}
    common = {9:"SUM(@6:@8)",11:"@9-@10",13:"@11-@12",15:"@13-@14",17:"@15-@16",19:"@17-@18",21:"@19/@20",
              31:"SUM(@23:@30)",36:"SUM(@32:@35)",39:"SUM(@36:@38)",40:"SUM(@25:@27)-@32",
              43:"@17",44:"@12",59:"@47+@48",60:"@13/@6",61:"@47/@6",62:"(@34-@23)/@11"}
    section_totals = {9,11,13,17,19,21,31,36,39,47,50,56,58,59}
    for k in range(1, 9):
        c, prev = col(k), col(k-1)
        expr = common.copy()
        if k <= 3:
            def rawref(key):
                return f"Actuals!{c}{j[key]}"
            expr.update({r: rawref(key) for r,key in historical.items()})
            expr.update({10:"+".join(rawref(x) for x in ["purchases","production","sga","exploration","pension","other_tax"]),
                         34:f'{rawref("debt_st")}+{rawref("debt_lt")}',45:[-194, -4255, -1826][k-1],
                         46:"@47-SUM(@43:@45)",48:"-SUM(@64:@65)",49:"@50-@48",55:"@56-SUM(@51:@54)",
                         64:f'-{rawref("cf_capex")}',65:[3090,2995,3299][k-1],66:[4082,3971,"Drivers!$B$34"][k-1]})
        else:
            dc = col(k-3)
            expr.update({
                6:f"^6*(1+Drivers!{dc}7)",7:"@6*$D$7/$D$6",8:"@6*0.004",10:f"@9-@6*Drivers!{dc}12-@12",
                12:"^29*Drivers!$B$22",14:"^34*Drivers!$B$24",16:"MAX(0,@15)*Drivers!$B$23",18:"@17*Drivers!$B$39",
                20:"AVERAGE(^66,@66)",23:"@58-@24",24:"^24",25:"@6*Drivers!$B$36",26:"@6*Drivers!$B$37",
                27:"^27",28:"^28+@65",29:"^29+@64-@12",30:"^30",32:"@6*Drivers!$B$38",33:"^33",34:"^34+@51",
                35:"^35",37:"^37+@19+@52+@54",38:"^38+@18+@53",42:"^58",45:"^40-@40",46:"0",
                47:"SUM(@43:@46)",48:f"-@6*Drivers!{dc}17",49:"0",50:"SUM(@48:@49)",
                51:"-MIN(^34,Drivers!$B$25)",52:"^52*(1+Drivers!$B$27)",53:"-@18*Drivers!$B$26",
                54:"-MIN(Drivers!$B$28,MAX(0,@42+@47+@50+SUM(@51:@53)-Drivers!$B$29),^66*Drivers!$B$41*0.2)",
                55:"0",56:"SUM(@51:@55)",57:"0",58:"@42+@47+@50+@56+@57",
                63:"MAX(0,Drivers!$B$29-@58)",64:"-@48*(1-$D$65/(-$D$48))",65:"-@48-@64",
                66:"^66+@54/Drivers!$B$41"})
        for r, form in expr.items():
            style = "pct" if r in (60,61) else "price" if r == 21 else "multiple" if r == 62 else "total" if r in section_totals else "num"
            b.put(s, f"{c}{r}", "="+form.replace("@", c).replace("^", prev) if isinstance(form,str) else form, style)
        for r, label, form in [
            (5,"Assets less liabilities and equity",f"Statements!{c}31-Statements!{c}39"),
            (6,"CFS ending cash less balance sheet cash",f"Statements!{c}58-SUM(Statements!{c}23:{c}24)"),
            (7,"Historical balances vs. SEC totals",f'ABS(Statements!{c}31-Actuals!{c}{j["assets"]})+ABS(Statements!{c}36-Actuals!{c}{j["liabilities"]})' if k<=3 else None),
            (8,"Historical EPS rounding difference",f'ROUND(Statements!{c}21,2)-Actuals!{c}{j["eps"]}' if k<=3 else None),
            (9,"Cash flow roll-forward",f"Statements!{c}42+Statements!{c}47+Statements!{c}50+Statements!{c}56+Statements!{c}57-Statements!{c}58"),
            (10,"Forecast cash floor shortfall",f"Statements!{c}63" if k>3 else None)
        ]:
            b.put(chk, f"A{r}", label, "label")
            if form: b.put(chk, f"{c}{r}", "="+form, "price")
    for r,label in [(5,"EBIT proxy"),(6,"Cash tax on EBIT"),(7,"NOPAT"),(8,"D&A addback"),(9,"Cash reinvestment"),(10,"Change in operating working capital"),(11,"Unlevered FCF"),(12,"Period"),(13,"Discounted FCF")]:
        b.put(d,f"A{r}",label,"label")
    for k in range(1,6):
        c,f=col(k),col(k+3)
        for r,form in {5:f"Statements!{f}13",6:f"-MAX(0,{c}5)*Drivers!$B$23",7:f"SUM({c}5:{c}6)",8:f"Statements!{f}12",
                       9:f"Statements!{f}48",10:f"Statements!{f}45",11:f"SUM({c}7:{c}10)",12:str(k),13:f"{c}11/(1+$B$22)^{c}12"}.items():
            b.put(d,f"{c}{r}","="+form,"num")
    valuation = [
        (16,"Cost of equity","=Drivers!B35+Drivers!B30*Drivers!B31","pct"),
        (17,"After-tax debt cost","=Drivers!B24*(1-Drivers!B23)","pct"),
        (18,"Equity capitalization","=Drivers!B33*Drivers!B34","num"),
        (19,"Gross debt","=Statements!D34","num"),
        (20,"Market equity weight","=B18/(B18+B19)","pct"),
        (21,"Perpetuity growth","=Drivers!B32","pct"),
        (22,"WACC","=B16*B20+B17*(1-B20)","pct"),
        (23,"Discounted forecast cash flow","=SUM(B13:F13)","num"),
        (24,"Terminal normalized UFCF","=F7*(1+B21)*(1-Drivers!B42)","num"),
        (25,"PV of terminal value","=IF(B22>B21,B24/(B22-B21)/(1+B22)^5,NA())","num"),
        (26,"Enterprise value","=SUM(B23,B25)","total"),
        (27,"Less gross debt","=-B19","num"),(28,"Add unrestricted cash","=Statements!D23","num"),
        (29,"Less book value of NCI","=-Statements!D38","num"),
        (30,"Common equity value","=SUM(B26:B29)","total"),(31,"Implied value / share","=B30/Drivers!B34","price"),
        (32,"Terminal share of enterprise value","=B25/B26","pct"),
        (33,"Upside / downside to reference","=B31/Drivers!B33-1","pct")
    ]
    for r,label,form,style in valuation: b.line(d,r,label,form,style)
    b.put(d,"A36","WACC / terminal growth", "head")
    for i, step in enumerate([-0.01,-0.005,0,0.005,0.01],1):
        c=col(i)
        b.put(d,f"{c}36",f"=$B$21+({step})","pct")
        rr=36+i
        b.put(d,f"A{rr}",f"=$B$22+({step})","pct")
        for cc in map(col,range(1,6)):
            b.put(d,f"{cc}{rr}",f"=IF($A{rr}<={cc}$36,NA(),(NPV($A{rr},$B$11:$F$11)+$F$7*(1+{cc}$36)*(1-Drivers!$B$42)/($A{rr}-{cc}$36)/(1+$A{rr})^5+SUM($B$27:$B$29))/Drivers!$B$34)","price")
    b.put(p,"A5","XOM","label")
    x = ["=Drivers!B33","=Drivers!B34",None,"=Statements!D34","=Statements!D23","=Statements!D38",None,"=Statements!D11",None,None,"=Statements!D19"]
    for i,v in enumerate(x,1):
        if v: b.put(p,f"{col(i)}5",v,"price" if i==1 else "num")
    for r,z in enumerate(rows("peers.csv"),6):
        b.put(p,f"A{r}",z["ticker"],"label")
        for c,key in {"B":"close","C":"shares","E":"debt","F":"cash","G":"nci","L":"income","M":"pretax","N":"interest","O":"da"}.items():
            b.put(p,f"{c}{r}",float(z[key]),"price_fact" if c=="B" else "fact")
        b.put(p,f"I{r}",f"=SUM(M{r}:O{r})","num")
    for c,label in {"M":"Pretax income","N":"Interest","O":"DD&A"}.items(): b.put(p,f"{c}4",label,"head")
    for r in (5,6,7):
        for c,f in {"D":f"B{r}*C{r}","H":f"SUM(D{r}:E{r})-F{r}+G{r}","J":f"H{r}/I{r}","K":f"D{r}/L{r}"}.items():
            b.put(p,f"{c}{r}","="+f,"multiple" if c in ("J","K") else "num")
    for r,label,formula,style in [(10,"Peer median EV / EBITDA","=MEDIAN(J6:J7)","multiple"),(11,"Peer median P/E","=MEDIAN(K6:K7)","multiple"),
                                (12,"XOM implied / share via EV","=(B10*I5-E5+F5-G5)/C5","price"),
                                (13,"XOM implied / share via P/E","=B11*L5/C5","price")]:
        b.line(p,r,label,formula,style)
    for r,label,v,style,note in [
        (5,"Active case","=Drivers!B40","text","Change Drivers B5. 1 Downside / 2 Base / 3 Upside."),
        (6,"Historical reference close","=Drivers!B33","price","31 Dec 2024 unadjusted close."),
        (7,"DCF implied value per share","=DCF!B31","price","Year-end discounting with normalized terminal reinvestment."),
        (8,"DCF upside / downside","=DCF!B33","pct","Relative to the historical reference close."),
        (9,"Peer EV / EBITDA value per share","=Comps!B12","price","Chevron and ConocoPhillips, median excluding XOM."),
        (10,"Peer P/E value per share","=Comps!B13","price","Historical multiples and earnings."),
        (11,"WACC","=DCF!B22","pct","Treasury observation plus modeled beta and risk premium."),
        (12,"FY2024 cash after reinvestment","=Statements!D59","num","CFO less cash PP&E additions and investments/advances."),
        (13,"FY2024 EBIT / sales","=Statements!D60","pct","Pretax earnings plus interest; retains affiliate income.")
    ]: b.line(cover,r,label,v,style,note)
    b.source_tab(["XOM24","XOM23","CVX24","COP24","PRICE","UST"])
    return b


def main():
    from .export import export_all
    from .transaction import deal_book
    from .project import project_book
    export_all({"A_ExxonMobil_Equity":eq_book(),"B_Exxon_Pioneer_Merger":deal_book(),"C_Gemini_Project_Finance":project_book()})


if __name__ == "__main__":
    main()
