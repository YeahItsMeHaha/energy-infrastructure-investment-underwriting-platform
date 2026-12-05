"""Alternative staged financing, IDC and illustrative partnership tax-equity waterfall."""
import json

from .workbooks import DATA, col

STRUCTURE=json.loads((DATA/"project_structure.json").read_text())


def add_structure(b, overview, checks):
    a=STRUCTURE
    c=b.tab("Construction","Construction and COD funding","Eight synthetic quarters ending December 2024 • Quarterly average-balance interest • USDm",["Construction schedule",*range(1,9)])
    t=b.tab("Tax Equity","Illustrative partnership flip","Opening COD contribution with modeled distributions, tax credits and cash tax allocations • USDm",["Operating allocation","COD",*range(1,26)])
    f=b.tab("Funding Returns","Dated investor cash flows","Eight construction quarters and 25 annual operating periods • Cash flow dates use an illustrative calendar",["Investor cash flow",*range(1,9),*range(1,26)])
    for r,label in {
        5:"Funding date",6:"Installed cost spend weights",7:"Installed cost spending",8:"Full-debt proxy opening balance",
        9:"Full-debt proxy IDC",10:"Full-debt proxy closing balance",12:"Senior opening funded balance",
        13:"Senior cash draw",14:"Capitalized IDC",15:"Closing senior balance",16:"Upfront debt fee and DSRA",
        17:"Tax-equity cash contribution",18:"Sponsor funding / (COD reimbursement)",19:"Funding allocation residual"
    }.items(): b.put(c,f"A{r}",label,"label")
    b.line(c,22,"Construction borrowing rate",a["construction_rate"],"pct_input")
    b.line(c,23,"Senior commitment inclusive of IDC","=Sizing!B29","num")
    b.line(c,24,"Financed cash spend percentage","=IF(I10>0,B23/I10,0)","pct")
    b.line(c,25,"Total senior cash debt draw","=SUM(B13:I13)","num")
    b.line(c,26,"Total capitalized IDC","=SUM(B14:I14)","num")
    b.line(c,27,"Total sponsor cash contributed","=SUM(B18:I18)","num")
    b.line(c,28,"Combined debt and equity funded uses","=SUM(B7:I7)+B26+SUM(B16:I16)","num")
    for j,x in enumerate(a["construction_weights"],1):
        k,p=col(j),col(j-1)
        b.put(c,f"{k}6",x,"pct_input")
        prev10=f"{p}10" if j>1 else "0"
        prev15=f"{p}15" if j>1 else "0"
        year,quarter=2023+(j-1)//4,(j-1)%4+1
        fml={5:f"DATE({year},{quarter*3+1},0)",7:f"{k}6*Inputs!$B$10",8:prev10,
             9:f"({k}8+{k}7/2)*$B$22/4",10:f"SUM({k}7:{k}9)",12:prev15,13:f"{k}7*$B$24",
             14:f"({k}12+{k}13/2)*$B$22/4",15:f"SUM({k}12:{k}14)",
             16:"SUM(Waterfall!B16,Waterfall!B33)" if j==8 else "0",
             17:"MIN('Tax Equity'!B36,MAX(0,SUM($B$7:$I$7)+SUM($B$16:$I$16)-SUM($B$13:$I$13)))" if j==8 else "0",
             18:f"{k}7+{k}16-{k}13-{k}17",
             19:f"{k}7+{k}14+{k}16-({k}15-{k}12)-SUM({k}17:{k}18)"}
        for r,x in fml.items(): b.put(c,f"{k}{r}","="+x,"date" if r==5 else "price")

    for r,label,key,style in [
        (33,"ITC-eligible installed costs","eligible_cost_share","pct"),(34,"ITC rate (modeled)","itc_rate","pct"),
        (35,"Depreciable basis reduction / ITC","itc_basis_reduction","pct"),(36,"Requested tax-equity contribution","tax_equity_funding","num"),
        (37,"Pre-flip investor cash share","tax_equity_cash_preflip","pct"),(38,"Pre-flip investor tax share","tax_equity_tax_preflip","pct"),
        (39,"Post-flip investor cash share","tax_equity_cash_postflip","pct"),(40,"Post-flip investor tax share","tax_equity_tax_postflip","pct"),
        (41,"Tax-equity target return","tax_equity_target","pct"),(42,"Earliest flip after operating year","minimum_flip_year","int"),
        (43,"Loss share usable against other income","loss_use_current","pct"),(44,"Maximum taxable income offset with NOL","nol_offset_cap","pct"),
        (45,"Tax equity assumed tax rate","tax_equity_tax_rate","pct"),(46,"Sponsor assumed tax rate","sponsor_tax_rate","pct")]:
        b.line(t,r,label,a[key],style+"_input")
    for j,rate in enumerate(a["macrs"],1):
        b.put(t,f"{col(j)}48",j,"head")
        b.put(t,f"{col(j)}49",rate,"pct_input")
    b.put(t,"A49","Accelerated depreciation schedule","label")
    for r,label,x,kind in [
        (50,"Gross modeled ITC","=Inputs!B10*B33*B34","price"),
        (51,"Opening depreciation basis incl. IDC","=Inputs!B10+Construction!B26-B50*B35","price"),
        (52,"Actual committed tax-equity funding","=Construction!I17","price"),
        (53,"First post-flip operating year",f'=IF(COUNTIF(C17:{col(26)}17,1)>0,MATCH(1,C17:{col(26)}17,0),"No flip")',"text")]:
        b.line(t,r,label,x,kind)
    # No year zero income allocations. Discounted cash flow starts at the COD investor contribution.
    b.put(t,"B30","=-B52","price")
    b.put(t,"B17",0,"int")
    for r,label in {
        5:"Operating year",6:"Unlevered taxes added back",7:"Opening cash trapped by credit conditions",8:"Closing incremental trapped cash",
        9:"Available partnership cash after senior debt",10:"Senior interest",11:"Initial-asset tax depreciation",
        12:"Battery augmentation tax depreciation",13:"Taxable partnership income before NOL",14:"ITC availability",
        15:"Investor cash share",16:"Investor tax items share",17:"Post-flip flag",18:"Cash distribution to tax equity",
        19:"Cash distribution to sponsor",20:"Tax-equity taxable income allocation",21:"Sponsor taxable income allocation",
        22:"Tax-equity opening loss carryforward",23:"Tax-equity closing loss carryforward",24:"Tax-equity tax cash flow",
        25:"Sponsor opening loss carryforward",26:"Sponsor closing loss carryforward",27:"Sponsor tax cash flow",
        28:"Tax equity credit allocation",29:"Sponsor credit allocation",30:"Tax investor cumulative PV at hurdle",
        31:"Tax investor after-tax cash flow",32:"Sponsor after-tax cash flow less support",54:"Cash allocation check",
        55:"Taxable income allocation check",56:"Credit allocation check",57:"Opening basis roll-forward",
        58:"Augmentation basis roll-forward"
    }.items(): b.put(t,f"A{r}",label,"label")
    for j in range(2,27):
        k,p=col(j),col(j-1)
        first=(j==2)
        prev_aug=f"{p}58" if not first else "0"
        prev_base=f"{p}57" if not first else "$B$51"
        exp={
            5:f"Operations!{k}5",6:f"-Operations!{k}19",7:f"{p}8",8:f"IF(Waterfall!{k}25,SUM({k}6:{k}7),0)",
            9:f"Waterfall!{k}27+SUM({k}6:{k}7)-{k}8",10:f"Waterfall!{k}9",
            11:f"IF({k}5<=6,$B$51*INDEX($B$49:$G$49,1,MAX(1,MIN(6,{k}5))),0)",
            12:f"IF(AND({k}5>=Inputs!$B$19,{k}5<Inputs!$B$19+6),INDEX(Inputs!$B$55:$B$57,Inputs!$B$5)*INDEX($B$49:$G$49,1,MAX(1,MIN(6,{k}5-Inputs!$B$19+1))),0)",
            13:f"Operations!{k}17-SUM({k}10:{k}12)",14:f"IF({k}5=1,$B$50,0)",
            15:f"IF({k}17,$B$39,$B$37)",16:f"IF({k}17,$B$40,$B$38)",
            17:f"IF(OR({p}17,AND({k}5>$B$42,{p}30>=0)),1,0)",
            18:f"{k}9*{k}15",19:f"{k}9-{k}18",20:f"{k}13*{k}16",21:f"{k}13-{k}20",
            22:f"{p}23",23:f"{k}22+MAX(0,-{k}20)*(1-$B$43)-MIN({k}22,MAX(0,{k}20)*$B$44)",
            24:f"(-MAX(0,{k}20)+MIN({k}22,MAX(0,{k}20)*$B$44)+MAX(0,-{k}20)*$B$43)*$B$45",
            25:f"{p}26",26:f"{k}25+MAX(0,-{k}21)*(1-$B$43)-MIN({k}25,MAX(0,{k}21)*$B$44)",
            27:f"(-MAX(0,{k}21)+MIN({k}25,MAX(0,{k}21)*$B$44)+MAX(0,-{k}21)*$B$43)*$B$46",
            28:f"{k}14*{k}16",29:f"{k}14-{k}28",30:f"{p}30+{k}31/(1+$B$41)^{k}5",
            31:f"SUM({k}18,{k}24,{k}28)",32:f"SUM({k}19,{k}27,{k}29)-Waterfall!{k}28",
            54:f"{k}9-SUM({k}18:{k}19)",55:f"{k}13-SUM({k}20:{k}21)",56:f"{k}14-SUM({k}28:{k}29)",
            57:f"{prev_base}-{k}11",58:f"{prev_aug}-Operations!{k}21-{k}12"
        }
        if first:
            exp.update({7:"0",22:"0",25:"0"})
        for r,x in exp.items():
            b.put(t,f"{k}{r}","="+x,"pct" if r in (15,16) else "int" if r in (5,17) else "price")

    for r,label in [(5,"Date"),(6,"Sponsor after-tax cash flow"),(7,"Tax-equity after-tax cash flow")]:
        b.put(f,f"A{r}",label,"label")
    for j in range(1,34):
        k=col(j)
        if j<=8: values=[f"Construction!{k}5",f"-Construction!{k}18",f"-Construction!{k}17"]
        else:
            x=col(j-7)
            values=[f"DATE(Operations!{x}6,12,31)",f"'Tax Equity'!{x}32",f"'Tax Equity'!{x}31"]
        for r,x in enumerate(values,5):
            b.put(f,f"{k}{r}","="+x,"date" if r==5 else "price")
    last=col(33)
    b.line(f,10,"Sponsor after-tax dated IRR",f"=XIRR(B6:{last}6,B5:{last}5)","pct")
    b.line(f,11,"Tax investor after-tax dated IRR",f"=XIRR(I7:{last}7,I5:{last}5)","pct")
    b.line(f,12,"First post-flip operating year","='Tax Equity'!B53","text")
    b.line(f,13,"Initial project tax credit","='Tax Equity'!B50","price")

    for r,label,value,n in [
        (17,"Alternative capitalized IDC","=Construction!B26","Synthetic construction financing at the same senior commitment."),
        (18,"Alternative tax-equity cash funding","=Construction!I17","Investor funds at COD and can reimburse previously funded sponsor spend."),
        (19,"Structured sponsor after-tax XIRR","='Funding Returns'!B10","Includes dated construction draws and allocated taxes and credit."),
        (20,"Structured tax-equity XIRR","='Funding Returns'!B11","Tax credit, distributions and modeled cash tax benefits.")]:
        b.line(overview,r,label,value,"price" if r<19 else "pct",n)
    for r,label,x in [
        (12,"Construction timing weights","=SUM(Construction!B6:I6)-1"),
        (13,"Capitalized construction debt ties to term loan","=Construction!I15-Waterfall!B13"),
        (14,"Construction sources less uses","=SUM(Construction!B25:B27)+Construction!I17-Construction!B28"),
        (15,"Maximum quarterly construction funding residual","=MAX(ABS(MAX(Construction!B19:I19)),ABS(MIN(Construction!B19:I19)))"),
        (16,"Accelerated depreciation weights","=SUM('Tax Equity'!B49:G49)-1"),
        (17,"Distribution / tax item allocation residual","=MAX(ABS(MAX('Tax Equity'!C54:AA56)),ABS(MIN('Tax Equity'!C54:AA56)))"),
        (18,"Tax credit tie-out","=SUM('Tax Equity'!C14:AA14)-'Tax Equity'!B50"),
        (19,"End-of-life initial and augmentation basis","=SUM('Tax Equity'!AA57:AA58)")]:
        b.line(checks,r,label,x,"price")
