"""Project finance workbook with base underwriting and fixed-debt operating stresses."""
from .workbooks import Book, CASES, INPUTS, col

ASSUMPTIONS = [
    (6,"Solar capacity (MWac)","solar_mw","int"),(7,"Storage capacity (MW)","battery_mw","int"),
    (8,"Storage nameplate energy (MWh)","battery_mwh","int"),(9,"PPA tenor (years)","ppa_years","int"),
    (10,"Installed cost at COD","capex","num"),(11,"Solar energy tariff ($/MWh)","solar_tariff","price"),
    (12,"Storage availability fee ($/kW-year)","storage_fee","price"),(13,"PV energy routed to storage","charging_share","pct"),
    (14,"AC round-trip efficiency","roundtrip","pct"),(15,"Annual PV degradation","degradation","pct"),
    (16,"Price escalation","price_escalator","pct"),(17,"Cost escalation","opex_escalator","pct"),
    (18,"Initial recurring maintenance capex","maintenance","price"),(19,"Augmentation year","augment_year","int"),
    (20,"Unlevered cash tax rate","tax","pct"),(21,"Straight-line depreciation years","depr_years","int"),
    (22,"Net modeled tax-credit proceeds (Year 1)","credit_proceeds","num"),(23,"Senior debt rate","debt_rate","pct"),
    (24,"Senior debt term (years)","tenor","int"),(25,"Target sizing DSCR","target_dscr","multiple"),
    (26,"Minimum sizing LLCR","min_llcr","multiple"),(27,"Maximum debt / installed costs","max_gearing","pct"),
    (28,"Distribution lock-up DSCR","lockup_dscr","multiple"),(29,"DSRA months of debt service","reserve_months","int"),
    (30,"Senior upfront fee","fee","pct"),(31,"Target sponsor IRR","equity_hurdle","pct")
]
DRIVERS = [(34,"Solar capacity factor","cf","pct"),(39,"Curtailment","curtail","pct"),
           (44,"Battery availability","availability","pct"),(49,"Initial operating costs","opex","price"),
           (54,"Augmentation capex in event year","augment_cost","price")]
YEARS = 25
LAST = col(YEARS+1)


def operating_rows(b, sheet, base=False):
    labels = {5:"Plant operating year",6:"Year-end calendar label",7:"PV gross generation (MWh)",8:"Curtailment loss (MWh)",
              9:"Battery charging from PV (MWh)",10:"Battery discharge (MWh)",11:"Delivered energy (MWh)",
              12:"Solar / delivered energy tariff ($/MWh)",13:"Contracted energy revenue",14:"Availability capacity revenue",
              15:"Total revenue",16:"Operating expenditure",17:"EBITDA",18:"Book tax depreciation",19:"Cash tax without interest shield",
              20:"Maintenance capex",21:"Battery augmentation capex",22:"CFADS"}
    for r,v in labels.items(): b.put(sheet,f"A{r}",v,"label")
    shift=2 if base else 0
    for i in range(2,YEARS+2):
        c=col(i)
        exp = {5:str(i-1),6:"2024+@5",7:f"Inputs!$B$6*8760*Inputs!$B${34+shift}*(1-Inputs!$B$15)^(@5-1)",
               8:f"@7*Inputs!$B${39+shift}",
               9:f"MIN(MAX(0,@7-@8)*Inputs!$B$13,Inputs!$B$8*365*Inputs!$B${44+shift}/Inputs!$B$14)",
               10:"@9*Inputs!$B$14",11:"@7-@8-@9+@10",12:"Inputs!$B$11*(1+Inputs!$B$16)^(@5-1)",
               13:"IF(@5<=Inputs!$B$9,@11*@12/1000000,0)",
               14:f"IF(@5<=Inputs!$B$9,Inputs!$B$7*Inputs!$B$12*Inputs!$B${44+shift}*(1+Inputs!$B$16)^(@5-1)/1000,0)",
               15:"SUM(@13:@14)",16:f"-Inputs!$B${49+shift}*(1+Inputs!$B$17)^(@5-1)",17:"SUM(@15:@16)",
               18:"IF(@5<=Inputs!$B$21,Inputs!$B$10/Inputs!$B$21,0)",19:"-MAX(0,@17-@18)*Inputs!$B$20",
               20:"-Inputs!$B$18*(1+Inputs!$B$17)^(@5-1)",21:f"-IF(@5=Inputs!$B$19,Inputs!$B${54+shift},0)",
               22:"SUM(@17,@19:@21)"}
        for row,f in exp.items():
            r=int(row)
            b.put(sheet,f"{c}{r}","="+f.replace("@",c),"int" if r in (5,6) else "total" if r in (15,17,22) else "price")
    return sheet


def project_book():
    b = Book()
    a = INPUTS["project"]
    front=b.tab("Overview","GEMINI  /  SOLAR + STORAGE CREDIT","Nevada • Public asset facts, hypothetical capital structure • USD millions unless noted",["Underwriting decision","Result","Interpretation"])
    ass=b.tab("Inputs","Gemini underwriting assumptions","Change B5 to stress the original fixed debt schedule • Editable assumptions in blue",["Operating and financing input","Value","Source or convention"])
    ops=b.tab("Operations","Power, storage and project cash flow","Battery consumes project generation. PV deliveries net charging and add battery discharge after losses.",["Operating schedule","COD",*range(1,26)])
    size=b.tab("Sizing","Base credit case and senior sizing","Base CFADS remains the original sizing basis for all operating stresses • Debt profile scales to the tightest bound",["Sizing schedule","COD",*range(1,26)])
    wf=b.tab("Waterfall","Debt sculpting and equity waterfall","Payment shortfalls draw DSRA and then require sponsor support • Annual periods • USD millions",["Waterfall","COD",*range(1,26)])
    sen=b.tab("Sensitivity","Debt capacity under tariff and rates","Standalone re-underwriting on the base operational shape • Five tariffs × five rates",["Debt rate / energy tariff",25,31,37,43,49])
    ck=b.tab("Checks","Project finance reconciliations","Zero differences expected • Equity funding shortfalls and lockups shown on Waterfall",["Check","Residual"])
    b.line(ass,5,"Operating case ID",2,"int_input","1 Downside / 2 Base / 3 Upside.")
    for r,label,key,kind in ASSUMPTIONS:
        b.line(ass,r,label,a[key],kind+("_fact" if r<=9 else "_input"),"GEM • public project fact" if r<=9 else "Illustrative assumption")
    b.line(ass,32,"Active case",'=CHOOSE(B5,"Downside","Base","Upside")',"text")
    for r,label,key,kind in DRIVERS:
        b.line(ass,r,label,f"=CHOOSE($B$5,B{r+1},B{r+2},B{r+3})",kind)
        for j,value in enumerate(a[key],1): b.line(ass,r+j,CASES[j-1],value,kind+"_input")
    operating_rows(b,ops)
    operating_rows(b,size,base=True)
    for r,label,val,style,note in [
        (25,"DSCR-supported capacity",f"=SUM(C26:{LAST}26)","num","PV of base permissible debt service."),
        (27,"LLCR-supported capacity",f"=SUM(C27:{LAST}27)/Inputs!B26","num","PV of loan-life base CFADS / minimum LLCR."),
        (28,"Gearing-supported capacity","=Inputs!B10*Inputs!B27","num","Gearing defined against installed project costs."),
        (29,"Selected senior term debt","=MAX(0,MIN(B25,B27:B28))","total",None),
        (30,"Binding sizing test",'=IF(B29<=0,"No leverage",IF(B29=B25,"DSCR",IF(B29=B27,"LLCR","Gearing")))',"text",None),
        (31,"Share of DSCR sculpt used","=IF(B25>0,B29/B25,0)","pct",None)
    ]: b.line(size,r,label,val,style,note)
    b.put(size,"A24","Maximum debt service (DSCR)","label")
    b.put(size,"A26","PV of maximum debt service","label")
    for i in range(2,YEARS+2):
        c=col(i)
        for r,f in {24:"IF(@5<=Inputs!$B$24,MAX(0,@22)/Inputs!$B$25,0)",
                    26:"@24/(1+Inputs!$B$23)^@5",
                    27:"IF(@5<=Inputs!$B$24,@22/(1+Inputs!$B$23)^@5,0)"}.items():
            b.put(size,f"{c}{r}","="+f.replace("@",c),"price")
    for r,label,v,style in [
        (5,"Debt tenor flag",0,"int"),(6,"CFADS",0,"price"),(7,"Senior debt drawing", "=Sizing!B29","num"),
        (8,"Opening principal",0,"price"),(9,"Cash interest",0,"price"),(10,"Sculpted debt service budget",0,"price"),
        (11,"Principal repayment",0,"price"),(12,"Scheduled senior debt service",0,"price"),(13,"Closing principal","=B7","price"),
        (14,"DSCR",None,"multiple"),(15,"Opening debt-service reserve",0,"price"),
        (16,"Senior initial reserve funding","=C12*Inputs!B29/12","price"),(17,"Debt-service reserve draw",0,"price"),
        (18,"Cash after debt service before reserve movements",0,"price"),(19,"Required closing debt-service reserve","=B16","price"),
        (20,"Mandatory reserve top-up from operations",0,"price"),(21,"Debt-service reserve release",0,"price"),
        (22,"Closing debt-service reserve","=B16","price"),(23,"Opening trapped cash",0,"price"),
        (24,"Cash available after reserve movements",0,"price"),(25,"Distribution lock-up flag",0,"int"),
        (26,"Closing trapped cash",0,"price"),(27,"Distributable cash to sponsor",0,"price"),
        (28,"Sponsor cash support required",0,"price"),(29,"Non-operating tax-credit proceeds",0,"price"),
        (30,"Net equity cash movement","=-B36","total"),(31,"Opening LLCR","=IF(B13>0,B46/B13,NA())","multiple"),
        (32,"Installed capital at COD","=Inputs!B10","price"),(33,"Upfront debt fee","=B7*Inputs!B30","price"),
        (34,"Total funding uses","=SUM(B32:B33)+B16","total"),(35,"Total senior funding","=B7","price"),
        (36,"Initial sponsor funding","=B34-B35","price"),(37,"Cash allocation residual",0,"price"),
        (38,"Below DSCR 1.00x",0,"int"),(39,"DSRA below target",0,"int"),(40,"Debt roll residual",0,"price"),
        (41,"PV of active loan-life CFADS",0,"price"),(43,"Sponsor IRR",f"=IF(MAX(C30:{LAST}30)>0,IRR(B30:{LAST}30),NA())","pct"),
        (44,"Sponsor NPV at target return",f"=NPV(Inputs!B31,C30:{LAST}30)+B30","price"),
        (45,"Equity investment multiple",f'=SUMIF(B30:{LAST}30,">0")/-SUMIF(B30:{LAST}30,"<0")',"multiple"),
        (46,"PV of loan-life CFADS (active case)",f"=SUM(C41:{LAST}41)","price"),
        (47,"Minimum DSCR in debt periods",f"=MIN(C14:{LAST}14)","multiple"),
        (48,"Periods with modeled cash support",f'=COUNTIF(C28:{LAST}28,">0.000001")',"int"),
        (49,"Periods below 1.00x DSCR",f"=SUM(C38:{LAST}38)","int"),
        (50,"Periods under distribution lock-up",f"=SUM(C25:{LAST}25)","int")
    ]:
        b.put(wf,f"A{r}",label,"label")
        if v is not None: b.put(wf,f"B{r}",v,style)
    for i in range(2,YEARS+2):
        c,p,n=col(i),col(i-1),col(i+1)
        next_service = f"{n}12" if i < YEARS+1 else "0"
        formula = {5:"IF(AND(Operations!@5<=Inputs!$B$24,@8>0.0000001),1,0)",6:"Operations!@22",7:"0",8:"~13",9:"@8*Inputs!$B$23",
                   10:"IF(@5,Sizing!@24*Sizing!$B$31,0)",
                   11:"IF(@5,MIN(@8,MAX(0,@10-@9)),0)",12:"SUM(@9,@11)",13:"MAX(0,@8-@11)",
                   14:'IF(@12>0.0000001,@6/@12,"")',15:"~22",16:"0",
                   17:"MIN(@15,MAX(0,@12-@6))",18:"@6-@12",19:f"{next_service}*Inputs!$B$29/12",
                   20:"MIN(MAX(0,@18),MAX(0,@19-(@15-@17)))",21:"MAX(0,@15-@17-@19)",
                   22:"@15-@17+@20-@21",23:"~26",24:"SUM(@18,@17,-@20,@21)",
                   25:"IF(AND(@5,OR(@14<Inputs!$B$28,@22+0.000001<@19)),1,0)",
                   26:"IF(@25,SUM(@23,MAX(0,@24)),0)",27:"IF(@25,0,MAX(0,@24)+@23)",
                   28:"MAX(0,-@24)",29:"IF(Operations!@5=1,Inputs!$B$22,0)",
                   30:"@27-@28+@29",37:"@24+@23+@28-@27-@26",
                   38:"IF(AND(@5,@14<1),1,0)",39:"IF(@22+0.000001<@19,1,0)",40:"@8-@11-@13",
                   41:"IF(Operations!@5<=Inputs!$B$24,@6/(1+Inputs!$B$23)^Operations!@5,0)"}
        for r,f in formula.items():
            b.put(wf,f"{c}{r}","="+f.replace("@",c).replace("~",p),"multiple" if r==14 else "total" if r in (6,12,13,27,30) else "int" if r in (5,25,38,39) else "price")
    # Separate annual cash flows from discount weights to keep native formulas short.
    b.put(sen,"A13","CFADS by solar tariff (USDm)","head")
    b.put(sen,"A20","Positive CFADS for DSCR limit","head")
    b.put(sen,"A27","Loan-life discount factors","head")
    sensitivity_last=col(YEARS)
    for i in range(1,6):
        tariff_col=col(i)
        b.put(sen,f"{tariff_col}4",[25,31,37,43,49][i-1],"price_input")
        for r in (13+i,20+i):
            b.put(sen,f"A{r}",f"={tariff_col}$4","price")
        for j in range(1,YEARS+1):
            c,q=col(j),col(j+1)
            if i==1:
                for header in (13,20,27):
                    b.put(sen,f"{c}{header}",j,"head")
            r=13+i
            delta=f"Sizing!{q}13*($A{r}/Inputs!$B$11-1)"
            cash=f"Sizing!{q}22+{delta}-MAX(0,Sizing!{q}17+{delta}-Sizing!{q}18)*Inputs!$B$20-Sizing!{q}19"
            b.put(sen,f"{c}{r}","="+cash,"price")
            b.put(sen,f"{c}{20+i}",f"=MAX(0,{c}{r})","price")
    for i,rate in enumerate([.045,.055,.0625,.075,.085]):
        r,df=5+i,28+i
        b.put(sen,f"A{r}",rate,"pct_input")
        b.put(sen,f"A{df}",f"=A{r}","pct")
        weights=f"$B{df}:${sensitivity_last}{df}"
        for j in range(1,YEARS+1):
            c=col(j)
            b.put(sen,f"{c}{df}",f"=IF({c}$27<=Inputs!$B$24,1/(1+$A{df})^{c}$27,0)","pct")
        for j in range(1,6):
            c=col(j)
            pv=f"SUMPRODUCT($B${13+j}:${sensitivity_last}${13+j},{weights})"
            ds=f"SUMPRODUCT($B${20+j}:${sensitivity_last}${20+j},{weights})"
            b.put(sen,f"{c}{r}",f"=MAX(0,MIN({ds}/Inputs!$B$25,{pv}/Inputs!$B$26,Sizing!$B$28))","price")
    for r,label,val in [(5,"Debt plus equity less funding uses","=Waterfall!B35+Waterfall!B36-Waterfall!B34"),
                        (6,"Senior debt residual at end of PPA",f"=Waterfall!{LAST}13"),
                        (7,"Final trapped cash and reserve",f"=SUM(Waterfall!{LAST}22,Waterfall!{LAST}26)"),
                        (8,"Absolute aggregate cash allocation residual",f"=ABS(MAX(Waterfall!C37:{LAST}37))+ABS(MIN(Waterfall!C37:{LAST}37))"),
                        (9,"Debt roll-forward residual",f"=ABS(MAX(Waterfall!C40:{LAST}40))+ABS(MIN(Waterfall!C40:{LAST}40))"),
                        (10,"Calibration at $37 and 6.25%",'=IF(AND(Inputs!B11=37,Inputs!B23=0.0625),Sensitivity!D7-Sizing!B29,0)')]:
        b.line(ck,r,label,val,"price")
    for r,label,v,style,note in [
        (5,"Selected operating case","=Inputs!B32","text","The senior lender keeps the base schedule for each operating stress."),
        (6,"Senior term debt at COD","=Sizing!B29","price","Hypothetical COD term debt; disclosed credit facilities include other tranches."),
        (7,"Binding sizing test","=Sizing!B30","text","Minimum of DSCR, LLCR and capex gearing constraints."),
        (8,"Initial sponsor equity","=Waterfall!B36","price","Includes transaction fee and initial debt-service reserve."),
        (9,"Minimum loan-life DSCR","=Waterfall!B47","multiple","Active case, measured before reserve draws and support."),
        (10,"Opening LLCR","=Waterfall!B31","multiple","Active CFADS discounted at the fixed borrowing rate over debt tenor."),
        (11,"Sponsor IRR","=Waterfall!B43","pct","Includes hypothetical Year 1 tax-credit proceeds."),
        (12,"Sponsor NPV at hurdle","=Waterfall!B44","price","Hurdle in Inputs B31."),
        (13,"Years below 1.00x DSCR","=Waterfall!B49","int","Periods where operating CFADS alone fails to pay debt."),
        (14,"Years with sponsor support","=Waterfall!B48","int","Cash deficit after modeled reserve use."),
        (15,"Year 1 available cash to lenders","=Operations!C22","price","Operating cash after unlevered taxes and sustaining capex.")
    ]: b.line(front,r,label,v,style,note)
    from .project_structure import add_structure
    add_structure(b,front,ck)
    b.source_tab(["GEM","COD","GEMFIN"])
    return b
