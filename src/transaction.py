"""Acquisition, financing, purchase accounting and sponsor counterfactual."""
from .workbooks import Book, CASES, INPUTS, col, rows


def deal_book():
    b = Book()
    a = INPUTS["deal"]
    panel = b.tab("Overview", "EXXONMOBIL  /  PIONEER NATURAL RESOURCES", "Closed May 3, 2024 • FY2023 standalone earnings anchor • USD millions", ["Deal at a glance", "Value", "Interpretation"])
    terms = b.tab("Terms", "Disclosed terms and modeled financing", "Blue cells can be edited • Base funding mix mirrors the announced all-stock structure", ["Metric", "Value", "Basis"])
    su = b.tab("Sources Uses", "Equity consideration and funding", "Legacy target debt is assumed and remains in the FY2023 standalone earnings base", ["Transaction bridge", "USDm", "Basis"])
    m = b.tab("Accretion", "Illustrative full-year EPS impact", "Years 1–3 are full pro forma periods • Closing share count is a separate disclosed reference", ["Bridge", "Year 1", "Year 2", "Year 3"])
    s = b.tab("Sensitivity", "Run-rate synergy and cash consideration", "Excel calculates Year 1 recurring EPS accretion for each combination", ["Cash % / synergy (USDm)", 0, 750, 1500, 2000, 3000, 4000])
    prec = b.tab("Precedents", "U.S. upstream M&A precedents", "Announced deal values • Most recent annual target filing available at announcement", ["Target", "Acquirer", "Announced", "Funding", "Equity value", "EV", "Pretax", "Interest", "DD&A", "Target EBITDA", "EV / EBITDA", "Announcement", "EV scope", "Target FY end", "Target filing", "Financial source"])
    lbo = b.tab("LBO", "Illustrative sponsor buyout of Pioneer", "Five-year sponsor counterfactual • Actual strategic consideration was all stock", ["Sponsor model", "At close", "Year 1", "Year 2", "Year 3", "Year 4", "Year 5"])
    check = b.tab("Checks", "Transaction checks", "Differences near zero, and offer/share crosscheck uses rounded announced terms", ["Check", "Value"])
    keys = [
        ("Announced equity value","announced_equity","num"),("Announced enterprise value","announced_ev","num"),
        ("Announced offer per Pioneer share","offer_price","price"),("Announced exchange ratio","exchange","ratio"),
        ("Actual closing shares issued (m)","closing_shares","num"),("Closing equity fair value","closing_consideration","num"),
        ("Closing assumed debt fair value","closing_debt_fv","num"),("FY2023 XOM common net income","buyer_income","num"),
        ("FY2023 XOM diluted shares (m)","buyer_shares","num"),("FY2023 PXD common net income","target_income","num"),
        ("FY2023 PXD pretax earnings","target_pretax","num"),("FY2023 PXD interest expense","target_interest","num"),
        ("FY2023 PXD DD&A","target_da","num"),("FY2023 PXD basic WA shares (m)","target_shares","num"),
        ("Modeled PP&E step-up","purchase_mark","num"),("Modeled PP&E incremental life","ppa_years","int"),
        ("Year 1 integration cost","integration","num"),("One-time transaction fees","fees","num"),
        ("Marginal tax rate on adjustments","tax","pct"),("Incremental cost of debt","cost_debt","pct"),
        ("Foregone yield on buyer cash","lost_cash_yield","pct"),("Debt-funded share of cash leg","borrow_mix","pct")
    ]
    for r, (label, key, kind) in enumerate(keys, 5):
        note = "Announcement / XOM24 Note 21 / FY23 filings" if r < 19 else "Analyst assumption"
        b.line(terms,r,label,a[key],kind+("_fact" if r < 19 else "_input"), note)
    b.line(terms,27,"Share of equity consideration in cash",0,"pct_input","0% is announced all-stock. Higher values are counterfactual.")
    b.line(terms,28,"Run-rate synergy case ID",2,"int_input","1 Downside / 2 Base / 3 Upside")
    b.line(terms,29,"Active synergy case",'=CHOOSE(B28,"Downside","Base","Upside")',"text")
    b.line(terms,30,"Active pre-tax run-rate synergy","=CHOOSE(B28,B31,B32,B33)","num")
    for r,case,val in zip(range(31,34),CASES,a["synergy"]): b.line(terms,r,case,val,"num_input")
    b.line(terms,34,"Acquirer earnings annual growth",a["buyer_growth"],"pct_input")
    b.line(terms,35,"Target earnings annual growth",a["target_growth"],"pct_input")
    b.line(terms,36,"Implied reference XOM price","=B7/B8","price","Back-solved from rounded offer and exchange ratio.")
    for r, value in enumerate(a["ramp"],37): b.line(terms,r,f"Year {r-36} synergy realization",value,"pct_input")
    funding = [
        (5,"Stock paid to selling holders","=Terms!B5*(1-Terms!B27)","Cash % is applied to announced equity value."),
        (6,"Cash paid to selling holders","=Terms!B5*Terms!B27","Funded with incremental debt or buyer cash."),
        (7,"Transaction fees","=Terms!B22","Model funds fees with existing cash."),
        (8,"Total uses","=SUM(B5:B7)",None),
        (10,"Stock issued","=B5",None),
        (11,"Incremental cash leg borrowing","=B6*Terms!B26",None),
        (12,"Buyer cash at closing","=SUM(B6:B7)-B11",None),
        (13,"Total sources","=SUM(B10:B12)",None),
        (15,"Model new shares (million)","=B10/Terms!B36","Announcement dollar sizing at implied reference price."),
        (16,"Target implied net debt at announcement","=Terms!B6-Terms!B5",None),
        (17,"PXD FY23 EBITDA proxy","=SUM(Terms!B15:B17)","Pretax earnings plus interest and DD&A."),
        (18,"Announced EV / PXD FY23 EBITDA","=Terms!B6/B17","Retrospective multiple using FY23 results.")
    ]
    for r,label,v,n in funding: b.line(su,r,label,v,"multiple" if r==18 else "total" if r in (8,13) else "num",n)
    labels = ["Standalone XOM net income","Standalone XOM diluted shares","Standalone XOM EPS","Standalone PXD net income",
              "Pretax realized synergy","Incremental PPA depreciation","Incremental debt interest","Foregone cash income",
              "Tax effect on recurring adjustments","Recurring adjustments after tax","Pro forma recurring common net income",
              "Pro forma diluted shares","Pro forma recurring EPS","Recurring accretion / dilution","One-time costs after tax",
              "Pro forma EPS incl. one-time costs","All-in accretion / dilution","Breakeven run-rate synergy (recurring)"]
    for r,label in enumerate(labels,5): b.put(m,f"A{r}",label,"label")
    for i in range(1,4):
        c=col(i)
        expr = {5:f"Terms!$B$12*(1+Terms!$B$34)^{i-1}",6:"Terms!$B$13",7:"@5/@6",8:f"Terms!$B$14*(1+Terms!$B$35)^{i-1}",
                9:f"Terms!$B$30*Terms!$B${i+36}",10:"-Terms!$B$19/Terms!$B$20",11:"-'Sources Uses'!$B$11*Terms!$B$24",
                12:"-('Sources Uses'!$B$12-'Sources Uses'!$B$7)*Terms!$B$25",13:"-SUM(@9:@12)*Terms!$B$23",
                14:"SUM(@9:@13)",15:"SUM(@5,@8,@14)",16:"@6+'Sources Uses'!$B$15",17:"@15/@16",18:"@17/@7-1",
                19:"-(Terms!$B$21+Terms!$B$22)*(1-Terms!$B$23)" if i==1 else "0",
                20:"(@15+@19)/@16",21:"@20/@7-1",
                22:f"IF(Terms!$B${i+36}>0,MAX(0,((@7*@16-@5-@8)/(1-Terms!$B$23)-SUM(@10:@12))/Terms!$B${i+36}),NA())"}
        for r,f in expr.items(): b.put(m,f"{c}{r}","="+f.replace("@",c),"pct" if r in (18,21) else "price" if r in (7,17,20) else "num")
    for r,x in enumerate([0,.15,.30,.45,.60],5):
        b.put(s,f"A{r}",x,"pct_input")
        for i in range(1,7):
            c=col(i)
            b.put(s,f"{c}{r}",f"=(Accretion!$B$5+Accretion!$B$8+({c}$4*Terms!$B$37+Accretion!$B$10-Terms!$B$5*$A{r}*(Terms!$B$26*Terms!$B$24+(1-Terms!$B$26)*Terms!$B$25))*(1-Terms!$B$23))/(Terms!$B$13+Terms!$B$5*(1-$A{r})/Terms!$B$36)/Accretion!$B$7-1","pct")
    for r,record in enumerate(rows("precedents.csv"),5):
        fields=("target","buyer","date","deal_mix","equity_usdm","ev_usdm","pretax","interest","da",None,None,
                "source","ev_scope","fiscal_end","financial_filed","financial_source")
        for i,key in enumerate(fields):
            if key and record[key]:
                x=float(record[key]) if key in ("equity_usdm","ev_usdm","pretax","interest","da") else record[key]
                b.put(prec,f"{col(i)}{r}",x,"num_fact" if isinstance(x,float) else "text")
        if record["pretax"]:
            b.put(prec,f"J{r}",f"=SUM(G{r}:I{r})","num")
            b.put(prec,f"K{r}",f"=F{r}/J{r}","multiple")
    b.line(prec,15,"Other-deal median EV / EBITDA","=MEDIAN(K6:K12)","multiple","Four other public-target transactions with eligible denominator.")
    b.line(prec,16,"Pioneer implied EV at peer median","=B15*J5","num","Applies latest publicly filed FY EBITDA as of announcement.")
    b.line(prec,17,"Other-deal sample count","=COUNT(K6:K12)","int")
    b.line(prec,18,"Announced transaction count","=COUNTA(A5:A12)","int")
    for r,label,val,kind in [
        (5,"Entry enterprise value","=Terms!B6","num"),(6,"Initial debt / FY2023 EBITDA",3.0,"multiple_input"),
        (7,"Funding fees",700,"num_input"),(8,"Interest rate",0.08,"pct_input"),(9,"Annual EBITDA growth",0.025,"pct_input"),
        (10,"Capex / EBITDA",0.42,"pct_input"),(11,"Cash tax rate",0.25,"pct_input"),(12,"Exit EV / EBITDA",6.5,"multiple_input"),
        (13,"Mandatory annual amortization",0.025,"pct_input"),(14,"Excess cash sweep",0.8,"pct_input"),
        (15,"Initial debt","=MIN(B5, B6*'Sources Uses'!B17)","num"),(16,"Initial sponsor equity","=SUM(B5,B7)-B15","num"),
        (17,"Sources less uses","=SUM(B15:B16)-SUM(B5,B7)","num"),
        (21,"EBITDA","='Sources Uses'!B17","num"), (25,"Free cash after interest and taxes",0,"num"),
        (26,"Debt at start of period","=B15","num"),(29,"Debt at end of period","=B15","num"),
        (30,"Cash at end of period",0,"num"),(31,"Sponsor cash flow","=-B16","num")
    ]: b.line(lbo,r,label,val,kind)
    for r,label in {22:"Capex",23:"Cash interest",24:"Cash tax",27:"Mandatory principal",28:"Discretionary repayment",32:"Required sponsor top-up"}.items(): b.put(lbo,f"A{r}",label,"label")
    for i in range(2,7):
        c,p=col(i),col(i-1)
        map_={21:f"{p}21*(1+$B$9)",22:"-@21*$B$10",23:"-@26*$B$8",
              24:"-MAX(0,@21+@23-Terms!$B$17)*$B$11",25:"SUM(@21:@24)",26:f"{p}29",
              27:"MIN(@26,$B$15*$B$13)",28:"MIN(MAX(0,@25-@27)*$B$14,@26-@27)",29:"@26-@27-@28",
              30:f"{p}30+MAX(0,@25-@27-@28)",31:"MAX(0,@21*$B$12-@29+@30)-@32" if i==6 else "-@32",
              32:"MAX(0,@27-@25)"}
        for r,f in map_.items(): b.put(lbo,f"{c}{r}","="+f.replace("@",c),"num")
    b.line(lbo,34,"Sponsor IRR","=IF(G31>0,IRR(B31:G31),NA())","pct")
    b.line(lbo,35,"Cash-on-cash multiple","=(G31+G32)/(B16+SUM(C32:G32))","multiple")
    for r,label,form in [(5,"Sources less uses","='Sources Uses'!B13-'Sources Uses'!B8"),
                         (6,"Equity value bridge","=Terms!B6-'Sources Uses'!B16-Terms!B5"),
                         (7,"Pro forma share reconciliation","=Accretion!B16-Terms!B13-'Sources Uses'!B15"),
                         (8,"Sensitivity anchor at 0% cash / 2bn synergy","=Sensitivity!E5-((Accretion!B5+Accretion!B8+(2000*Terms!B37+Accretion!B10)*(1-Terms!B23))/(Terms!B13+Terms!B5/Terms!B36)/Accretion!B7-1)"),
                         (9,"LBO sources less uses","=LBO!B17")]: b.line(check,r,label,form,"price")
    for r,label,v,style,n in [
        (5,"Announced enterprise value","=Terms!B6","num","$64.5bn inclusive of net debt at announcement."),
        (6,"Actual shares issued at close (m)","=Terms!B9","num","Public acquisition accounting figure."),
        (7,"Year 1 standalone EPS","=Accretion!B7","price",None),(8,"Year 1 recurring EPS","=Accretion!B17","price",None),
        (9,"Year 1 recurring accretion","=Accretion!B18","pct","Rolls the FY2023 earnings anchor into a full-year pro forma."),
        (10,"Year 1 all-in accretion","=Accretion!B21","pct","After modeled fees and integration expense."),
        (11,"Breakeven run-rate synergy","=Accretion!B22","num","Recurring EPS neutral in Year 1 at active financing."),
        (12,"Announcement EV / FY23 EBITDA","='Sources Uses'!B18","multiple","Retrospective denominator."),
        (13,"Sponsor counterfactual IRR","=LBO!B34","pct","Five-year, standalone financing case.")
    ]: b.line(panel,r,label,v,style,n)
    b.source_tab(["DEAL","CLOSE","XOM24","XOM23","PXD23","PROXY","HESS","MARATHON","ENDEAVOR","MRO23","CALLON","PDCE","ENCINO","COTERRA","PXD22","HES22","CPE22","PDC22"])
    return b
