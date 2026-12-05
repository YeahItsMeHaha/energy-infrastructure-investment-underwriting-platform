"""Independent numeric validation and scenario readouts for the released models."""
import argparse
import json
from math import isclose
from pathlib import Path

import numpy as np
from openpyxl import load_workbook
from scipy.optimize import brentq

from .workbooks import ROOT, INPUTS
from .equity_validation import equity_case, value_publication_cutoffs
from .project_structure import STRUCTURE


def npv(rate, cash_flows):
    periods = np.arange(1, len(cash_flows)+1)
    return float(np.sum(np.asarray(cash_flows)/(1+rate)**periods))


def merger_case(case, cash_mix=0):
    a = INPUTS["deal"]
    offer_reference = a["offer_price"]/a["exchange"]
    issued = a["announced_equity"]*(1-cash_mix)/offer_reference
    incremental = a["announced_equity"]*cash_mix
    cost = incremental*(a["borrow_mix"]*a["cost_debt"]+(1-a["borrow_mix"])*a["lost_cash_yield"])
    depreciation = a["purchase_mark"]/a["ppa_years"]
    eps, standalone, all_in = [], [], []
    for y, ramp in enumerate(a["ramp"]):
        acquirer = a["buyer_income"]*(1+a["buyer_growth"])**y
        target = a["target_income"]*(1+a["target_growth"])**y
        adjustments = (a["synergy"][case]*ramp-depreciation-cost)*(1-a["tax"])
        shares = a["buyer_shares"]+issued
        eps.append((acquirer+target+adjustments)/shares)
        standalone.append(acquirer/a["buyer_shares"])
        one_off = (a["integration"]+a["fees"])*(1-a["tax"]) if y == 0 else 0
        all_in.append((acquirer+target+adjustments-one_off)/shares/standalone[-1]-1)
    neutral = ((standalone[0]*(a["buyer_shares"]+issued)-a["buyer_income"]-a["target_income"])/(1-a["tax"])+depreciation+cost)/a["ramp"][0]
    return {"eps":eps,"standalone":standalone,"recurring":[u/v-1 for u,v in zip(eps,standalone)],
            "all_in":all_in,"breakeven":max(0,neutral),"new_shares":issued}


def project_cfads(case, tariff=None):
    a=INPUTS["project"]
    y=np.arange(a["ppa_years"])
    gross = a["solar_mw"]*8760*a["cf"][case]*(1-a["degradation"])**y
    net_pv = gross*(1-a["curtail"][case])
    charged = np.minimum(net_pv*a["charging_share"],a["battery_mwh"]*365*a["availability"][case]/a["roundtrip"])
    delivered = net_pv-charged*(1-a["roundtrip"])
    operating_cash = (delivered*(a["solar_tariff"] if tariff is None else tariff)/1e6
                      +a["battery_mw"]*a["storage_fee"]*a["availability"][case]/1000)*(1+a["price_escalator"])**y
    operating_cash -= a["opex"][case]*(1+a["opex_escalator"])**y
    taxable = operating_cash - np.where(y<a["depr_years"],a["capex"]/a["depr_years"],0)
    cash = operating_cash - a["tax"]*np.maximum(0,taxable) - a["maintenance"]*(1+a["opex_escalator"])**y
    cash[a["augment_year"]-1] -= a["augment_cost"][case]
    return cash


def project_case(case):
    a=INPUTS["project"]
    n,r=a["tenor"],a["debt_rate"]
    active, lender=project_cfads(case), project_cfads(1)
    possible=np.maximum(0,lender[:n])/a["target_dscr"]
    bounds={"DSCR":npv(r,possible),"LLCR":npv(r,lender[:n])/a["min_llcr"],"Gearing":a["capex"]*a["max_gearing"]}
    binding=min(bounds,key=bounds.get)
    debt=bounds[binding]
    paid=possible*debt/bounds["DSCR"]
    debt_path=[debt]
    for service in paid:
        opening=debt_path[-1]
        debt_path.append(opening-min(opening,max(0,service-r*opening)))
    service=np.pad(paid,(0,len(active)-len(paid)))
    dsra=service[0]*a["reserve_months"]/12
    equity=a["capex"]+debt*a["fee"]+dsra-debt
    payments=[-equity]
    trapped=0
    support=locks=0
    for i,cash in enumerate(active):
        shortfall=max(0,service[i]-cash)
        draw=min(dsra,shortfall)
        next_target=(service[i+1] if i+1<len(service) else 0)*a["reserve_months"]/12
        refuel=min(max(0,cash-service[i]),max(0,next_target-dsra+draw))
        release=max(0,dsra-draw-next_target)
        dsra += refuel-draw-release
        remainder=cash-service[i]+draw-refuel+release
        lock=i<n and (cash/service[i]<a["lockup_dscr"] or dsra+1e-6<next_target)
        if lock:
            trapped+=max(0,remainder)
            distribution=0
        else:
            distribution=max(0,remainder)+trapped
            trapped=0
        equity_support=max(0,-remainder)
        support+=equity_support>1e-6
        locks+=lock
        payments.append(distribution-equity_support+(a["credit_proceeds"] if i==0 else 0))
    coverage=active[:n]/paid
    irr=brentq(lambda rate: payments[0]+npv(rate,payments[1:]),-.35,1.50)
    return {"debt":debt,"equity":equity,"bounds":bounds,"binding":binding,"llcr":npv(r,active[:n])/debt,
            "dscr":float(min(coverage)),"irr":irr,"npv":payments[0]+npv(a["equity_hurdle"],payments[1:]),
            "breach_years":int(np.count_nonzero(coverage<1)),"support_years":int(support),"lock_years":int(locks),
            "cfads":active.tolist(),"debt_balance":debt_path,"dscr_curve":coverage.tolist()}


def verify_books(model_dir, case=1, cash_mix=0):
    value_publication_cutoffs()
    files=["A_ExxonMobil_Equity","B_Exxon_Pioneer_Merger","C_Gemini_Project_Finance"]
    books=[load_workbook(model_dir/(name+".xlsx"),data_only=True,read_only=True) for name in files]
    eq,deal,pf=books
    try:
        for book in books:
            for ws in book:
                for row in ws.iter_rows():
                    for cell in row:
                        if cell.data_type=="e":
                            raise ValueError(f"{ws.title}!{cell.coordinate} contains {cell.value}")
        eq_result=equity_case(case)
        deal_result=merger_case(case,cash_mix)
        pf_result=project_case(case)
        structure=STRUCTURE
        installed=INPUTS["project"]["capex"]
        full_balance=0
        for weight in structure["construction_weights"]:
            draw=installed*weight
            full_balance+=draw+(full_balance+draw/2)*structure["construction_rate"]/4
        idc=pf_result["debt"]*(1-installed/full_balance)
        gross_itc=installed*structure["eligible_cost_share"]*structure["itc_rate"]
        comparisons = [(pf,"Construction","B26",idc),(pf,"Tax Equity","B50",gross_itc),(eq,"DCF","B22",eq_result["wacc"]),(eq,"DCF","B31",eq_result["value"]),
                       (eq,"DCF","B32",eq_result["terminal_weight"]),
                       (eq,"Statements","F6",eq_result["sales"]),(eq,"Statements","F19",eq_result["income"]),
                       (eq,"DCF","B33",eq_result["stub_years"]),(eq,"Commodity","E8",equity_case(case,10,.5)["value"]),(deal,"Accretion","B17",deal_result["eps"][0]),
                       (deal,"Accretion","B18",deal_result["recurring"][0]),(deal,"Accretion","B21",deal_result["all_in"][0]),
                       (deal,"Accretion","B22",deal_result["breakeven"]),(pf,"Waterfall","B36",pf_result["equity"]),
                       (pf,"Sizing","B29",pf_result["debt"]),(pf,"Waterfall","B31",pf_result["llcr"]),
                       (pf,"Waterfall","B43",pf_result["irr"]),(pf,"Waterfall","B44",pf_result["npv"]),
                       (pf,"Waterfall","B47",pf_result["dscr"]),(pf,"Waterfall","B48",pf_result["support_years"]),
                       (pf,"Waterfall","B49",pf_result["breach_years"]),(pf,"Waterfall","B50",pf_result["lock_years"])]
        for book,sheet,cell,expected in comparisons:
            actual=book[sheet][cell].value
            if not isinstance(actual,(float,int)) or not isclose(actual,expected,rel_tol=1e-8,abs_tol=1e-6):
                raise ValueError(f"{sheet}!{cell} is {actual}, expected {expected}")
        checks = [(eq,5,9,11),(eq,12,16,2),(deal,5,9,2),(pf,5,19,2)]
        for book,rmin,rmax,cmax in checks:
            for row in book["Checks"].iter_rows(min_row=rmin,max_row=rmax,min_col=2,max_col=cmax):
                for c in row:
                    if c.value is not None and abs(c.value)>1e-6:
                        raise ValueError(f"Reconciliation failed at Checks!{c.coordinate}: {c.value}")
        return {
            "equity":[equity_case(i) for i in range(3)],"merger":[merger_case(i) for i in range(3)],
            "project":[project_case(i) for i in range(3)],
            "peer_ev_value":eq["Comps"]["B14"].value,"peer_pe_value":eq["Comps"]["B15"].value,
            "precedent_median":deal["Precedents"]["B15"].value,"precedent_pioneer":deal["Precedents"]["K5"].value,
            "lbo_irr":deal["LBO"]["B34"].value,"lbo_multiple":deal["LBO"]["B35"].value,
            "structure":{k:pf["Overview"][c].value for k,c in {"idc":"B17","tax_equity":"B18","sponsor_irr":"B19","tax_equity_irr":"B20"}.items()},
            "flip_year":pf["Tax Equity"]["B53"].value
        }
    finally:
        for book in books:
            book.close()


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--models",type=Path,default=ROOT/"models")
    parser.add_argument("--result",type=Path)
    parser.add_argument("--case",type=int,choices=range(1,4),default=2)
    parser.add_argument("--cash-mix",type=float,default=0.0)
    args=parser.parse_args()
    result=verify_books(args.models,args.case-1,args.cash_mix)
    if args.result:
        args.result.write_text(json.dumps(result,indent=2)+"\n")
    print("Passed Excel error scan, independent output comparisons and financial reconciliations.")
