"""Independent forecasts and date checks for Model A."""
from datetime import date
from statistics import mean

from .equity import EQ, YEARS, equity_actuals
from .workbooks import rows


def actual_ltm():
    fy, old, new=({k:float(v) for k,v in x.items() if v and k!="year"} for x in equity_actuals()[-3:])
    def flow(k):
        return fy[k]-old[k]+new[k]
    sales=flow("sales")
    ebit=sum(flow(k) for k in ("sales","affiliate_income","other_income"))-sum(flow(k) for k in (
        "purchases","production","sga","da","exploration","pension","other_tax"))
    income=ebit-flow("interest")-flow("income_tax")-flow("nci_income")
    return new, dict(sales=sales,ebit=ebit,income=income,nci_income=flow("nci_income"),
                     reinvest=-flow("cf_capex")+flow("advances"),ppe_spend=-flow("cf_capex"),
                     cfo=flow("cfo"),ebitda=ebit+flow("da"),prior_net_income=fy["sales"]+fy["affiliate_income"]+fy["other_income"]-sum(fy[k] for k in (
        "purchases","production","sga","da","exploration","pension","other_tax","interest","income_tax","nci_income")))


def equity_case(case, oil_shock=0, gas_shock=0):
    a=EQ
    market=rows("equity_market.csv")
    history=[x for x in market if x["observation_date"]<=a["financial_end"]]
    wti=mean(float(x["DCOILWTICO"]) for x in history if x["DCOILWTICO"])
    gas=mean(float(x["DHHNGSP"]) for x in history if x["DHHNGSP"])
    rfr=float(next(x["DGS10"] for x in market if x["observation_date"]==a["rate_observed"]))/100
    opening,ltm=actual_ltm()
    data=rows("xom_segments.csv")
    def trailing(record,key):
        return float(record[f"{key}_fy25"])-float(record[f"{key}_9m25"])+float(record[f"{key}_9m26"])
    sales0=[trailing(x,"sales") for x in data]
    eb0=[trailing(x,"pretax")+trailing(x,"interest") for x in data]
    wc0=opening["ar"]+opening["inventory"]+opening["other_ca"]-opening["ap"]
    nppe=opening["ppe"]
    debt=opening["debt_st"]+opening["debt_lt"]
    shares=opening["end_shares"]
    cap=shares*a["close"]
    wacc=(cap*(rfr+a["erp"]*a["beta"])+debt*a["debt_cost"]*(1-a["tax"]))/(cap+debt)
    npv=0.0
    fcf=[]
    ev_base=opening["cash"]-debt-opening["nci_equity"]
    asof=date.fromisoformat(a["valuation_date"])
    stub=(date(asof.year,12,31)-asof).days/365
    for j,year in enumerate(YEARS):
        period=j+1
        changes=[(1+g+a["activity_shift"][case])**period for g in a["segment_growth"]]
        corporate_factor=(1+a["corp_growth"])**period
        sales=sum(b*g for b,g in zip(sales0,changes))+(ltm["sales"]-sum(sales0))*corporate_factor
        ebit=sum(b*g*n for b,g,n in zip(eb0,changes,a["ebit_normalization"]))+(ltm["ebit"]-sum(eb0))*corporate_factor
        ebit+=(a["wti"][case][j]+oil_shock-wti)*a["liquids_mm_bd"]*365*a["oil_capture"]
        ebit+=(a["henry"][case][j]+gas_shock-gas)*a["gas_mmcf_d"]*.365*a["gas_capture"]
        d_and_a=nppe*a["da_rate"]
        capex=sales*a["reinvestment"][j]
        nppe=nppe-d_and_a+capex*ltm["ppe_spend"]/ltm["reinvest"]
        nwc=(opening["ar"]+opening["inventory"]-opening["ap"])*sales/ltm["sales"]+opening["other_ca"]
        tax=max(0,ebit)*a["tax"]
        nopat=ebit-tax
        cashflow=nopat+d_and_a-capex+wc0-nwc
        wc0=nwc
        fcf.append(cashflow)
        elapsed=(date(year,12,31)-asof).days/365
        npv+=cashflow/(1+wacc)**elapsed
    npv+=fcf[0]*stub/(1+wacc)**stub
    g=a["terminal_growth"]
    terminal=nopat*(1+g)*(1-a["terminal_reinvestment"])/(wacc-g)/(1+wacc)**elapsed
    ev=npv+terminal
    return {"value":(ev+ev_base)/shares,"wacc":wacc,"terminal_weight":terminal/ev,"ufcf":fcf,
            **ltm,"stub_years":stub,"rf":rfr}


def value_publication_cutoffs():
    valuation=date.fromisoformat(EQ["valuation_date"])
    assert date.fromisoformat(EQ["financial_end"]) < date.fromisoformat(EQ["filing_date"]) <= valuation
    for peer in rows("peers.csv"):
        assert date.fromisoformat(peer["shares_date"]) <= date.fromisoformat(peer["filed"]) <= valuation
    for deal in rows("precedents.csv"):
        if deal["financial_filed"]:
            assert date.fromisoformat(deal["fiscal_end"]) < date.fromisoformat(deal["financial_filed"]) < date.fromisoformat(deal["date"])
