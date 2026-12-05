"""Point-in-time ExxonMobil model with segment-level operating forecasts."""
import json
from datetime import date

from .workbooks import Book, CASES, DATA, col, rows

EQ = json.loads((DATA/"equity_drivers.json").read_text())
PERIODS = ["FY2022", "FY2023", "FY2024", "FY2025", "9M2025", "9M2026"]
YEARS = range(2027,2032)


def excel_date(value):
    return (date.fromisoformat(value)-date(1899,12,30)).days


def equity_actuals():
    historical=rows("xom_actuals.csv")
    for i,x in enumerate(historical):
        x.update(wc=[-194,-4255,-1826][i],advances=[3090,2995,3299][i],end_shares=[4082,3971,4353][i])
    return historical+rows("xom_updates.csv")


def equity_book():
    b=Book()
    a=EQ
    overview=b.tab("Overview","EXXONMOBIL  /  EQUITY RESEARCH","2026-12-04 U.S. close • Q3 2026 financials and FY2025 annual comparatives • USDm except per share",["Valuation summary","Result","Basis"])
    inputs=b.tab("Drivers","Market and operating assumptions","Scenario IDs are 1 Downside, 2 Base and 3 Upside. Blue cells are inputs.",["Driver",*YEARS])
    seg=b.tab("Segments","Segment operating forecast","External sales and pretax-plus-interest proxies • Partner and internal sales economics remain in EBIT",["Segment build","FY25","9M25","9M26","LTM Sep26",*YEARS])
    st=b.tab("Statements","Integrated financial statements","LTM flows = FY2025 − 9M2025 + 9M2026 • September 2026 balance opening proxy for FY2027",["Financial statement","FY22A","FY23A","FY24A","FY25A","LTM Sep26",*YEARS])
    dcf=b.tab("DCF","Discounted cash flow","Cash flows valued as of the reference close • Stub uses Year 1 cash run rate",["Cash flow and valuation",*YEARS])
    commodity=b.tab("Commodity","WTI and Henry Hub sensitivity","Parallel shocks to active WTI and Henry Hub paths • Apply before modeled corporate tax",["WTI / Henry Hub move",-1,-.5,0,.5,1])
    comp=b.tab("Comps","Trading valuation by business mix","Common pricing date of 2026-12-04. LTM financials through September 2026.",["Ticker","Business mix","Close","Shares (m)","Market cap","Debt","Cash","NCI","Preferred","EV","LTM EBITDA","EV/EBITDA","LTM common NI","P/E","Q3 filed","Share date"])
    chk=b.tab("Checks","Point-in-time and accounting checks","Zero differences expected • Cash-floor shortfall is a separate risk diagnostic",["Control","FY22A","FY23A","FY24A","FY25A","LTM Sep26",*YEARS])
    raw=b.tab("Actuals","Sourced ExxonMobil financial data","FY22–25 statements and 9M comparative filings • Standalone 9M25 source stores flow data",["Line item",*PERIODS])
    peer_raw=b.tab("Peer Inputs","Sourced peer financial data","Flow data periods shown in column names. Values in USDm unless stated.",["Ticker","Business mix","Close","Shares","Share date","Debt","Cash","NCI","Preferred","PBT FY25","PBT 9M25","PBT 9M26","Int FY25","Int 9M25","Int 9M26","D&A FY25","D&A 9M25","D&A 9M26","NI FY25","NI 9M25","NI 9M26","Latest filing","10-Q ID","10-K ID"])
    actuals=equity_actuals()
    keys={key:i for i,key in enumerate(dict.fromkeys([*actuals[0],*actuals[-1]]),5) if key!="year"}
    for key,r in keys.items():
        b.put(raw,f"A{r}",key.replace("_"," "),"label")
        for i,x in enumerate(actuals,1):
            if x.get(key) not in ("",None):
                b.put(raw,f"{col(i)}{r}",float(x[key]),"num_fact")

    def src(key,period):
        return f"Actuals!{period}{keys[key]}"

    def val(sheet,c,r,expr,style="num"):
        b.put(sheet,f"{c}{r}","="+expr,style)

    b.line(inputs,5,"Scenario ID",2,"int_input")
    b.line(inputs,6,"Active case",'=CHOOSE(B5,"Downside","Base","Upside")',"text")
    for start,label,key in [(8,"WTI ($/bbl)","wti"),(13,"Henry Hub ($/MMBtu)","henry")]:
        for r,n in enumerate([label,*CASES],start):
            b.put(inputs,f"A{r}",n,"label")
        for i in range(1,6):
            c=col(i)
            val(inputs,c,start,f"CHOOSE($B$5,{c}{start+1},{c}{start+2},{c}{start+3})","price")
            for j,x in enumerate(a[key],1):
                b.put(inputs,f"{c}{start+j}",x[i-1],"price_input")
    for r,label,key,fmt in [
        (18,"XOM close ($/share)","close","price"),(19,"Treasury 10Y, prior observation","rf","pct"),
        (20,"WTI LTM Sep 2026","ltm_wti","price"),(21,"Henry Hub LTM Sep 2026","ltm_henry","price"),
        (22,"Liquids volume (million bbl/day)","liquids_mm_bd","ratio"),(23,"Gas volume (million cf/day)","gas_mmcf_d","num"),
        (24,"Oil EBIT capture","oil_capture","pct"),(25,"Gas EBIT capture","gas_capture","pct"),
        (26,"Corporate residual growth","corp_growth","pct"),(27,"D&A / opening PP&E","da_rate","pct"),
        (28,"Corporate tax rate","tax","pct"),(29,"Interest / opening debt","debt_cost","pct"),
        (30,"Scheduled annual repayment","debt_paydown","num"),(31,"NCI payout","nci_payout","pct"),
        (32,"Dividend growth","dividend_growth","pct"),(33,"Annual buyback budget","target_buyback","num"),
        (34,"Cash floor","cash_floor","num"),(35,"Levered beta","beta","price"),
        (36,"Equity risk premium","erp","pct"),(37,"Perpetuity growth","terminal_growth","pct"),
        (38,"Terminal NOPAT reinvestment","terminal_reinvestment","pct")]:
        b.line(inputs,r,label,a[key],fmt+("_fact" if r<=23 else "_input"))
    for r,label,k in [(39,"Equity valuation date","valuation_date"),(40,"Latest balance sheet date","financial_end"),
                      (41,"Latest XOM 10-Q filing date","filing_date"),(42,"Treasury observation date","rate_observed")]:
        b.line(inputs,r,label,excel_date(a[k]),"date_fact")
    b.line(inputs,43,"Common shares at 30 Sep 2026","="+src("end_shares","G"),"num")
    b.line(inputs,44,"Active annual activity shift","=CHOOSE(B5,B45,B46,B47)","pct")
    for r,(case,v) in enumerate(zip(CASES,a["activity_shift"]),45):
        b.line(inputs,r,case,v,"pct_input")
    for r,label in [(49,"Total reinvestment / sales"),(50,"Receivables / sales"),(51,"Inventory / sales"),
                    (52,"Payables / sales"),(53,"NCI share of net income"),(54,"Cash PP&E share of reinvestment")]:
        b.put(inputs,f"A{r}",label,"label")
    for i,n in enumerate(a["reinvestment"],1):
        b.put(inputs,f"{col(i)}49",n,"pct_input")
    for r,f in [(50,"Statements!F25/Statements!F6"),(51,"Statements!F26/Statements!F6"),(52,"Statements!F32/Statements!F6"),
                (53,"Statements!F18/Statements!F17"),(54,"-Statements!F64/Statements!F48")]:
        val(inputs,"B",r,f,"pct")
    b.put(inputs,"A56","Segment","head")
    b.put(inputs,"B56","Activity growth","head")
    b.put(inputs,"C56","EBIT normalization","head")

    names=rows("xom_segments.csv")
    for i,row in enumerate(names):
        k=5+i*6
        b.put(inputs,f"A{57+i}",row["segment"],"label")
        b.put(inputs,f"B{57+i}",a["segment_growth"][i],"pct_input")
        b.put(inputs,f"C{57+i}",a["ebit_normalization"][i],"pct_input")
        for offset,label in enumerate([f'{row["segment"]} external sales',"Pretax income","Interest expense","EBIT proxy","Price adjustment","Forecast EBIT incl. price"]):
            b.put(seg,f"A{k+offset}",label,"head" if not offset else "label")
        for j,period in enumerate(["fy25","9m25","9m26"],1):
            c=col(j)
            for offset,field in enumerate(["sales","pretax","interest"]):
                b.put(seg,f"{c}{k+offset}",float(row[f"{field}_{period}"]),"num_fact")
            val(seg,c,k+3,f"{c}{k+1}+{c}{k+2}")
            val(seg,c,k+5,f"{c}{k+3}","total")
        for offset in (0,1,2,3,5):
            r=k+offset
            val(seg,"E",r,f"B{r}-C{r}+D{r}","total" if offset==5 else "num")
        for j in range(5,10):
            c,p,inp=col(j),col(j-1),col(j-4)
            val(seg,c,k,f"{p}{k}*(1+Drivers!$B${57+i}+Drivers!$B$44)")
            val(seg,c,k+3,f"{c}{k}*$E${k+3}/$E${k}*Drivers!$C${57+i}")
            price=f"(Drivers!{inp}8-Drivers!$B$20)*Drivers!$B$22*365*Drivers!$B$24+(Drivers!{inp}13-Drivers!$B$21)*Drivers!$B$23*365/1000*Drivers!$B$25" if i==0 else "0"
            val(seg,c,k+4,price)
            val(seg,c,k+5,f"{c}{k+3}+{c}{k+4}","total")
    for r,title in [(30,"Corporate external sales residual"),(31,"Corporate and financing EBIT residual"),
                    (33,"Consolidated external sales"),(34,"Consolidated EBIT proxy")]:
        b.put(seg,f"A{r}",title,"label")
    sale_rows=[5,11,17,23]; ebit_rows=[10,16,22,28]
    for j in range(1,10):
        c,p=col(j),col(j-1)
        sales="+".join(f"{c}{r}" for r in sale_rows)
        earnings="+".join(f"{c}{r}" for r in ebit_rows)
        if j<=4:
            x={"B":"E","C":"F","D":"G"}.get(c)
            operating=src("sales",x) if x else "Statements!F6"
            pbt=f"SUM({src('sales',x)},{src('affiliate_income',x)},{src('other_income',x)})-SUM({','.join(src(k,x) for k in ('purchases','production','sga','da','exploration','pension','other_tax'))})" if x else "Statements!F13"
            val(seg,c,30,f"{operating}-({sales})")
            val(seg,c,31,f"{pbt}-({earnings})")
        else:
            val(seg,c,30,f"{p}30*(1+Drivers!$B$26)")
            val(seg,c,31,f"{p}31*(1+Drivers!$B$26)")
        val(seg,c,33,f"SUM({sales},{c}30)","total")
        val(seg,c,34,f"SUM({earnings},{c}31)","total")

    labels={5:"INCOME STATEMENT",6:"Operating sales",7:"Equity affiliate income",8:"Other income",9:"Revenue and other income",
            10:"Cash costs and deductions",11:"EBITDA proxy",12:"D&A and depletion",13:"EBIT proxy",14:"Interest expense",
            15:"Pretax income",16:"Income taxes",17:"Consolidated net income",18:"Noncontrolling net income",19:"Common net income",
            20:"Diluted share proxy (million)",21:"Diluted EPS",22:"BALANCE SHEET",23:"Unrestricted cash",24:"Restricted cash",
            25:"Receivables",26:"Inventory",27:"Other current assets",28:"Investments and advances",29:"Net PP&E",30:"Other long-term assets",
            31:"Assets",32:"Payables and accruals",33:"Income taxes payable",34:"Debt",35:"Other liabilities",36:"Liabilities",
            37:"Common equity",38:"Noncontrolling equity",39:"Liabilities and equity",40:"Operating working capital",
            41:"CASH FLOW STATEMENT",42:"Opening cash incl. restricted",43:"Consolidated net income",44:"D&A addback",45:"Working capital movement",
            46:"Other CFO adjustments",47:"CFO",48:"Cash reinvestment",49:"Other investing",50:"CFI",51:"Net debt cash flow",
            52:"Common dividends",53:"NCI dividends",54:"Repurchases",55:"Other financing",56:"CFF",57:"FX impact",
            58:"Closing cash incl. restricted",59:"CFO less cash reinvestment",60:"EBIT / sales",61:"Gross debt / EBITDA",
            62:"Cash-floor shortfall",64:"Cash PP&E additions",65:"Cash investments / advances",66:"Ending common shares (m)"}
    source_flows={6:"sales",7:"affiliate_income",8:"other_income",12:"da",14:"interest",16:"income_tax",18:"nci_income",45:"wc",
                  47:"cfo",50:"cfi",51:"net_debt_flow",52:"dividend",53:"nci_dividend",54:"buyback",56:"cff",57:"fx",65:"advances"}
    source_bal={23:"cash",24:"restricted_cash",25:"ar",26:"inventory",27:"other_ca",28:"investments",29:"ppe",30:"other_assets",
                32:"ap",33:"income_tax_payable",35:"other_lt",37:"common_equity",38:"nci_equity",58:"cash_close",66:"end_shares"}
    totals={9,11,13,19,31,36,39,47,50,56,58,59}
    for r,label in labels.items():
        b.put(st,f"A{r}",label,"head" if r in (5,22,41) else "label")
    for i in range(1,11):
        c,p=col(i),col(i-1)
        exp={9:"SUM(@6:@8)",11:"@9-@10",13:"@11-@12",15:"@13-@14",17:"@15-@16",19:"@17-@18",
             21:"@19/@20",31:"SUM(@23:@30)",36:"SUM(@32:@35)",39:"SUM(@36:@38)",40:"SUM(@25:@27)-@32",
             43:"@17",44:"@12",48:"-SUM(@64:@65)",59:"@47+@48",60:"@13/@6",61:"@34/@11"}
        if i<=5:
            orig=c if i<5 else "G"
            def flow(key):
                return src(key,orig) if i<5 else f"({src(key,'E')}-{src(key,'F')}+{src(key,'G')})"
            exp.update({r:flow(k) for r,k in source_flows.items()})
            exp.update({r:src(k,orig) for r,k in source_bal.items()})
            exp.update({10:"+".join(flow(k) for k in ("purchases","production","sga","exploration","pension","other_tax")),
                        20:src("wa_shares",orig) if i<5 else f"{src('wa_shares','E')}+0.75*({src('wa_shares','G')}-{src('wa_shares','F')})",
                        34:f"{src('debt_st',orig)}+{src('debt_lt',orig)}",42:src('cash_open',orig) if i<5 else src('cash_close','F'),
                        46:"@47-SUM(@43:@45)",49:"@50-@48",55:"@56-SUM(@51:@54)",64:"-"+flow('cf_capex')})
        else:
            inp,sc=col(i-5),col(i-1)
            exp.update({6:f"Segments!{sc}33",7:"@6*$F$7/$F$6",8:"@6*0.004",10:f"@9-Segments!{sc}34-@12",
                        12:"~29*Drivers!$B$27",14:"~34*Drivers!$B$29",16:"MAX(0,@15)*Drivers!$B$28",
                        18:"@17*Drivers!$B$53",20:"AVERAGE(~66,@66)",23:"@58-@24",24:"~24",
                        25:"@6*Drivers!$B$50",26:"@6*Drivers!$B$51",27:"~27",28:"~28+@65",29:"~29+@64-@12",
                        30:"~30",32:"@6*Drivers!$B$52",33:"~33",34:"~34+@51",35:"~35",37:"~37+SUM(@19,@52,@54)",
                        38:"~38+SUM(@18,@53)",42:"~58",45:"~40-@40",46:"0",47:"SUM(@43:@46)",49:"0",50:"SUM(@48:@49)",
                        51:"-MIN(~34,Drivers!$B$30)",52:"~52*(1+Drivers!$B$32)",53:"-@18*Drivers!$B$31",
                        54:"-MIN(Drivers!$B$33,MAX(0,@42+@47+@50+SUM(@51:@53)-Drivers!$B$34),~66*Drivers!$B$18*0.2)",
                        55:"0",56:"SUM(@51:@55)",57:"0",58:"SUM(@42,@47,@50,@56,@57)",62:"MAX(0,Drivers!$B$34-@58)",
                        64:f"@6*Drivers!{inp}49*Drivers!$B$54",65:f"@6*Drivers!{inp}49-@64",66:"~66+@54/Drivers!$B$18"})
        for r,f in exp.items():
            val(st,c,r,f.replace('@',c).replace('~',p),"total" if r in totals else "pct" if r==60 else "multiple" if r==61 else "price" if r==21 else "num")

        for r,label,f in [
            (5,"Assets less liabilities and equity",f"Statements!{c}31-Statements!{c}39"),
            (6,"Cash flow to balance sheet",f"Statements!{c}58-SUM(Statements!{c}23:{c}24)"),
            (7,"Historical totals tie to filing",f"ABS(Statements!{c}31-{src('assets',c if i<5 else 'G')})+ABS(Statements!{c}36-{src('liabilities',c if i<5 else 'G')})" if i<=5 else None),
            (8,"Cash flow roll-forward",f"SUM(Statements!{c}42,Statements!{c}47,Statements!{c}50,Statements!{c}56,Statements!{c}57)-Statements!{c}58"),
            (9,"Forecast segment sales and EBIT tie",f"ABS(Statements!{c}6-Segments!{col(i-1)}33)+ABS(Statements!{c}13-Segments!{col(i-1)}34)" if i>5 else None),
            (10,"Cash floor diagnostic",f"Statements!{c}62" if i>5 else None)]:
            b.put(chk,f"A{r}",label,"label")
            if f: val(chk,c,r,f,"price")
    b.line(chk,12,"XOM filing after valuation date","=MAX(0,Drivers!B41-Drivers!B39)","int")
    b.line(chk,13,"Market rate after valuation date","=MAX(0,Drivers!B42-Drivers!B39)","int")
    b.line(chk,14,"Sensitivity center less base DCF","=Commodity!D7-DCF!B31","price")
    b.line(chk,15,"WACC sensitivity center less DCF","=DCF!D40-DCF!B31","price")
    b.line(chk,16,"Peer filing dates after price date","=COUNTIF(Comps!O6:O11,\">\"&Drivers!B39)","int")
    add_valuation(b, dcf, commodity, years=YEARS)
    add_comps(b, comp, peer_raw)

    for r,label,f,style,note in [
        (5,"Active case","=Drivers!B6","text","Change Drivers B5 to reforecast all segments."),
        (6,"XOM reference close","=Drivers!B18","price","December 4, 2026 unadjusted regular close."),
        (7,"DCF implied value / share","=DCF!B31","price","LTM Sep 2026 inputs, modeled 2026 stub and FY2027–31."),
        (8,"DCF upside / downside","=B7/B6-1","pct","Point-in-time price reference. Scenario output."),
        (9,"Peer EV / EBITDA implied / share","=Comps!B14","price","Median of CVX, COP, OXY, EOG and FANG."),
        (10,"Peer P/E implied / share","=Comps!B15","price","MPC is a refining reference only."),
        (11,"WACC","=DCF!B22","pct","Uses the preceding public Treasury observation."),
        (12,"LTM CFO less cash reinvestment","=Statements!F59","num","FY2025 less 9M2025 plus 9M2026."),
        (13,"LTM operating sales","=Statements!F6","num","September 30, 2026."),
        (14,"Latest public filing date","=Drivers!B41","date","XOM Form 10-Q with Q3 2026 results."),
        (15,"Valuation date","=Drivers!B39","date","Common close across all tickers."),
        (16,"LTM common income","=Statements!F19","num",None)]:
        b.line(overview,r,label,f,style,note)
    b.source_tab(["XOMQ","XOM25","XOM24","XOM23","PRICE26","RATE26","WTI","HH",
                  *[x[k] for x in rows('peers.csv') for k in ('quarter_source','annual_source')]])
    return b


def add_valuation(b,d,s,years):
    summaries=[
        (16,"Cost of equity","=Drivers!B19+Drivers!B35*Drivers!B36","pct"),
        (17,"After-tax debt cost","=Drivers!B29*(1-Drivers!B28)","pct"),
        (18,"Equity capitalization","=Drivers!B18*Drivers!B43","num"),
        (19,"Gross debt","=Statements!F34","num"),
        (20,"Equity weight","=B18/SUM(B18:B19)","pct"),
        (21,"Perpetuity growth","=Drivers!B37","pct"),
        (22,"WACC","=B16*B20+B17*(1-B20)","pct"),
        (23,"PV of explicit cash flows and stub","=SUM(B13:F13)+B35","num"),
        (24,"Normalized terminal UFCF","=F7*(1+B21)*(1-Drivers!B38)","num"),
        (25,"PV of terminal value","=IF(B22>B21,B24/(B22-B21)/(1+B22)^F12,NA())","num"),
        (26,"Enterprise value","=SUM(B23,B25)","total"),
        (27,"Less gross debt","=-B19","num"),
        (28,"Add unrestricted cash","=Statements!F23","num"),
        (29,"Less book value of NCI","=-Statements!F38","num"),
        (30,"Common equity value","=SUM(B26:B29)","total"),
        (31,"DCF implied value / share","=B30/Drivers!B43","price"),
        (32,"Terminal share of enterprise value","=B25/B26","pct"),
        (33,"Post-reference stub years","=(DATE(YEAR(Drivers!B39),12,31)-Drivers!B39)/365","ratio"),
        (34,"2026 stub cash flow proxy","=B11*B33","num"),
        (35,"PV of 2026 stub","=B34/(1+B22)^B33","num")
    ]
    for r,label,value,kind in summaries:
        b.line(d,r,label,value,kind)
    for r,label in [(5,"EBIT proxy"),(6,"Model cash tax on EBIT"),(7,"NOPAT"),(8,"D&A addback"),(9,"Cash reinvestment"),
                    (10,"Change in operating working capital"),(11,"Unlevered FCF"),(12,"Discount years (actual/365)"),
                    (13,"PV of annual UFCF")]:
        b.put(d,f"A{r}",label,"label")
    for i,y in enumerate(years,1):
        c,f=col(i),col(i+5)
        for r,formula in [(5,f"Statements!{f}13"),(6,f"-MAX(0,{c}5)*Drivers!$B$28"),(7,f"SUM({c}5:{c}6)"),
                          (8,f"Statements!{f}12"),(9,f"Statements!{f}48"),(10,f"Statements!{f}45"),
                          (11,f"SUM({c}7:{c}10)"),(12,f"(DATE({y},12,31)-Drivers!$B$39)/365"),
                          (13,f"{c}11/(1+$B$22)^{c}12")]:
            b.put(d,f"{c}{r}","="+formula,"ratio" if r==12 else "num")
    b.put(d,"A37","WACC / growth","head")
    for i,shift in enumerate([-.01,-.005,0,.005,.01],1):
        rr=37+i
        b.put(d,f"A{rr}",f"=$B$22+({shift})","pct")
        b.put(d,f"{col(i)}37",f"=$B$21+({shift})","pct")
        annual="+".join(f"${c}$11/(1+$A{rr})^${c}$12" for c in "BCDEF")
        for c in "BCDEF":
            terminal=f"$F$7*(1+{c}$37)*(1-Drivers!$B$38)/($A{rr}-{c}$37)/(1+$A{rr})^$F$12"
            form=f"=IF($A{rr}>{c}$37,({annual}+$B$34/(1+$A{rr})^$B$33+{terminal}+SUM($B$27:$B$29))/Drivers!$B$43,NA())"
            b.put(d,f"{c}{rr}",form,"price")

    for r,label,form,kind,n in [
        (12,"Oil EBIT per $1 WTI","=Drivers!B22*365*Drivers!B24","price","USDm annual marginal EBIT."),
        (13,"Gas EBIT per $1 Henry Hub","=Drivers!B23*365/1000*Drivers!B25","price",None),
        (14,"PV of $1 annual taxed EBIT","=SUM(B18:F18)+DCF!B33/(1+DCF!B22)^DCF!B33","ratio",None),
        (15,"PV of $1 terminal taxed EBIT","=(1+DCF!B21)*(1-Drivers!B38)/(DCF!B22-DCF!B21)/(1+DCF!B22)^DCF!F12","ratio",None),
        (16,"After-tax PV per $1 annual EBIT","=SUM(B14:B15)*(1-Drivers!B28)","ratio","Pass-through assumes positive EBIT and fixed non-price costs."),
        (17,"After-tax PV per $1 EBIT per share","=B16/Drivers!B43","ratio",None)]:
        b.line(s,r,label,form,kind,n)
    for c in "BCDEF":
        b.put(s,f"{c}18",f"=1/(1+DCF!$B$22)^DCF!{c}12","ratio")
    for r,shock in enumerate([-20,-10,0,10,20],5):
        b.put(s,f"A{r}",shock,"price_input")
        for c in "BCDEF":
            b.put(s,f"{c}{r}",f"=DCF!$B$31+($A{r}*$B$12+{c}$4*$B$13)*$B$17","price")


def add_comps(b,p,raw):
    peers=rows("peers.csv")
    for r,x in enumerate(peers,5):
        for i,(key,v) in enumerate(x.items()):
            if key in ("filed","shares_date"):
                value,style=excel_date(v),"date_fact"
            else:
                try:
                    value=float(v)
                    style="price_fact" if key=="close" else "num_fact"
                except ValueError:
                    value,style=v,"text"
            b.put(raw,f"{col(i)}{r}",value,style)

    for c,f in {"A":"XOM","B":"Integrated","C":"=Drivers!B18","D":"=Drivers!B43","F":"=Statements!F34","G":"=Statements!F23",
                "H":"=Statements!F38","I":0,"K":"=Statements!F11","M":"=Statements!F19","O":"=Drivers!B41","P":"=Drivers!B40"}.items():
        b.put(p,f"{c}5",f,"date" if c in "OP" else "price" if c=="C" else "text" if c in "AB" else "num")
    for r in range(6,6+len(peers)):
        a=r-1
        for c,x in {"A":"A","B":"B","C":"C","D":"D","F":"F","G":"G","H":"H","I":"I","O":"V","P":"E"}.items():
            b.put(p,f"{c}{r}",f"='Peer Inputs'!{x}{a}","date" if c in "OP" else "price" if c=="C" else "text" if c in "AB" else "num")
        eb="+".join(f"('Peer Inputs'!{u}{a}-'Peer Inputs'!{v}{a}+'Peer Inputs'!{w}{a})" for u,v,w in ("JKL","MNO","PQR"))
        b.put(p,f"K{r}","="+eb,"num")
        b.put(p,f"M{r}",f"='Peer Inputs'!S{a}-'Peer Inputs'!T{a}+'Peer Inputs'!U{a}","num")
    for r in range(5,6+len(peers)):
        for c,f in {"E":f"C{r}*D{r}","J":f"SUM(E{r},F{r},H{r},I{r})-G{r}",
                    "L":f'IF(K{r}>0,J{r}/K{r},"NM")',"N":f'IF(M{r}>0,E{r}/M{r},"NM")'}.items():
            b.put(p,f"{c}{r}","="+f,"multiple" if c in "LN" else "num")
    for r,label,f,fmt,note in [
        (13,"Median EV / EBITDA proxy","=MEDIAN(L6:L10)","multiple","Integrated and upstream. MPC outside pooled peer set."),
        (14,"XOM implied / share via EV","=(K5*B13-F5+G5-H5-I5)/D5","price",None),
        (15,"XOM implied / share via P/E","=M5*MEDIAN(N6:N10)/D5","price",None),
        (16,"Chevron-only implied / share","=(K5*L6-F5+G5-H5-I5)/D5","price","Closest integrated peer."),
        (17,"Upstream median EV / EBITDA","=MEDIAN(L7:L10)","multiple","COP, OXY, EOG and FANG. Mix and GAAP special items vary.")]:
        b.line(p,r,label,f,fmt,note)
