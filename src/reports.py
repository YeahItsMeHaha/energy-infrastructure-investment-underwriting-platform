"""Generate the analyst deliverables from the reconciled workbook results."""
import argparse
import json
from pathlib import Path

from .workbooks import INPUTS, ROOT, SOURCES
from .equity import EQ


def pct(v):
    return f"{v:.1%}"


def usd(v):
    return f"${v:,.0f}m"


def documents(m):
    eq=m["equity"]
    pf=m["project"]
    e,p=eq[1],pf[1]
    close=EQ["close"]
    eq_rows=[[case,f'${point["value"]:.2f}',f'{point["value"]/close-1:+.1%}'] for case,point in zip(["Downside","Base","Upside"],eq)]
    pf_rows=[[case,f'{point["dscr"]:.2f}x',f'{point["llcr"]:.2f}x',pct(point["irr"]),
              str(point["breach_years"])] for case,point in zip(["Downside","Base","Upside"],pf)]
    return [
        {
            "slug":"Equity_Research_ExxonMobil","series":"PUBLIC EQUITY RESEARCH","title":"ExxonMobil",
            "subtitle":"December 4, 2026 valuation | NYSE: XOM",
            "pages":[
                [
                    ("callout",f"Valuation stance: Watchlist at ${close:.2f}. Base DCF implies ${e['value']:.2f} per share ({e['value']/close-1:+.1%} versus the reference close). Pooled trading comparables imply ${m['peer_ev_value']:.2f}–${m['peer_pe_value']:.2f} per share. [1–3]"),
                    ("heading","Latest results and through-cycle earnings"),
                    ("para","ExxonMobil's November 2 filing covers the nine months ended September 30, 2026. Nine-month common income rose to $34.1bn from $22.3bn. Both crude and gas realizations and wider refining margins helped the third quarter, while Middle East volume disruption weighed on production. The model normalizes refining profitability from recent levels. [1]"),
                    ("table",["USD billions","FY2024","FY2025","LTM Sep 2026"],[
                        ["Operating sales","339.2","323.9",f"{e['sales']/1000:.1f}"],["Common net income","33.7","28.8",f"{e['income']/1000:.1f}"],
                        ["Cash from operations","55.0","52.0",f"{e['cfo']/1000:.1f}"],["Cash after modeled reinvestment","27.4","19.5",f"{(e['cfo']-e['reinvest'])/1000:.1f}"]]),
                    ("heading","Segment performance and catalysts"),
                    ("para","The forecast builds external sales and EBIT separately for Upstream, Energy Products, Chemical Products and Specialty Products. A corporate residual bridges the segment data to the consolidated statements. Track liquids and gas realizations, Guyana and Permian volumes, refinery utilization, and cash reinvestment. [1–2]"),
                    ("heading","Commodity sensitivity"),
                    ("para","A parallel $10/bbl WTI shock raises modeled annual upstream EBIT by roughly $4.6bn before tax. A parallel $0.50/MMBtu Henry Hub shock adds roughly $0.4bn. The benchmark paths and pass-through fractions are assumptions. The model holds volumes, working capital and downstream costs constant in this sensitivity.")
                ],
                [
                    ("heading","Valuation range at December 4, 2026 close"),
                    ("table",["Scenario","DCF per share",f"vs. ${close:.2f} close"],eq_rows),
                    ("para",f"The {pct(e['wacc'])} WACC uses the {e['rf']:.2%} December 3 Treasury observation. Terminal value accounts for {pct(e['terminal_weight'])} of enterprise value. The model includes a 27-day year-end stub based on FY2027 cash-flow assumptions. September debt, cash and book NCI serve as balance-sheet proxies through the valuation date. [1, 4]"),
                    ("para","The pooled median uses Chevron, ConocoPhillips, Occidental, EOG and Diamondback. Marathon Petroleum is shown as a downstream reference. The common-date equity pricing uses reported unadjusted closes and publicly disclosed shares. Differences in business mix and special items, including Occidental's divestiture effects, can distort ratios. [3, 5–7]"),
                    ("heading","As-of and data basis"),
                    ("para","The Q3 filing precedes the price reference. LTM flows use FY2025 less nine months of 2025 plus nine months of 2026. The 2024 workbook in the initial GitHub release is a retrospective case because its FY2024 filings came after the 2024 quote. The forward years in this release are analytical scenarios."),
                    ("heading","Sources"),
                    ("sources",["XOMQ","XOM25","PRICE26","RATE26","CVXQ","COPQ","OXYQ"])
                ]
            ]
        },
        {
            "slug":"Credit_Memo_Gemini","series":"INFRASTRUCTURE CREDIT MEMORANDUM","title":"Gemini Solar + Storage",
            "subtitle":"Clark County, Nevada | Illustrative senior debt and sponsor equity",
            "pages":[
                [
                    ("callout",f"Defer approval at the modeled terms. Base DSCR and opening LLCR are both {p['dscr']:.2f}x on {usd(p['debt'])} of senior term debt. Downside minimum DSCR falls to {pf[0]['dscr']:.2f}x, and base sponsor IRR of {pct(p['irr'])} misses the 10.0% hurdle."),
                    ("heading","Asset and financing context"),
                    ("para","Gemini combines 690 MWac of solar with a 380 MW / 1,416 MWh battery. The project reached commercial operation in 2024 and has a 25-year PPA with NV Energy. Sponsor releases describe roughly $1.9bn of credit facilities and tax-equity financing, including roughly $1.3bn of credit facilities across construction/term, a tax-equity bridge and letters of credit. [1–3]"),
                    ("para","This case assumes a single synthetic COD funding, an 18-year senior loan at 6.25% and six months of debt service in reserve. The model uses $1.2bn installed capital, $37/MWh delivered energy, a $135/kW-year storage availability payment and $270m of Year 1 net tax-credit proceeds. These values are analyst assumptions with no representation of the actual contract or tax-equity waterfall."),
                    ("heading","Debt sizing and risk"),
                    ("table",["Debt bound","USD millions","Constraint"],[
                        ["DSCR capacity",usd(p["bounds"]["DSCR"]),"1.35x sculpt target"],
                        ["LLCR capacity",usd(p["bounds"]["LLCR"]),"1.45x opening minimum"],
                        ["Gearing capacity",usd(p["bounds"]["Gearing"]),"65% of installed costs"],
                        ["Selected senior loan",usd(p["debt"]),"LLCR binds"]]),
                    ("para",f"Initial sponsor funding is {usd(p['equity'])}. Year 1 base CFADS is {usd(p['cfads'][0])}. The debt schedule scales permissible service to the binding limit. The loan is scheduled to mature before the PPA ends, leaving a seven-year modeled tail.")
                ],
                [
                    ("heading","Operating stress on the same debt schedule"),
                    ("table",["Scenario","Min. DSCR","COD LLCR","Equity IRR","Years < 1.00x"],pf_rows),
                    ("para",f"The downside combines weaker generation and availability with higher curtailment, costs and Year 12 augmentation. Year 12 breaches 1.00x. The reserve covers the modeled service deficit and the waterfall locks distributions for {pf[0]['lock_years']} year. The base sponsor NPV at 10.0% is {usd(p['npv'])}."),
                    ("heading","Credit conditions for reconsideration"),
                    ("para","Obtain executed tariff, availability and curtailment clauses, plus dispatch and warranty documentation. Underwrite an independent energy assessment and require a funded augmentation plan. Reprice senior debt or reduce leverage until downside coverage and reserve replenishment meet the lender's policy. Re-run sponsor economics with validated tax-credit eligibility, transfer proceeds and timing."),
                    ("heading","Staged funding and partnership flip"),
                    ("para",f"The alternative structure draws debt across eight synthetic quarters and capitalizes {usd(m['structure']['idc'])} of construction interest. A {usd(m['structure']['tax_equity'])} COD tax-equity contribution may reimburse sponsor capital. Modeled sponsor and tax-equity XIRRs are {pct(m['structure']['sponsor_irr'])} and {pct(m['structure']['tax_equity_irr'])}. The investor moves to its post-flip share in operating year {m['flip_year']}."),
                    ("para","The alternative calculates accelerated depreciation, modeled investment tax credit and basis reduction, interest deductions, loss carryforwards and investor-specific taxes. The credit model uses simulated economics, a synthetic calendar and conservative senior sizing. Qualification, recapture, basis and legal allocation rules require transaction-specific diligence."),
                    ("heading","Sources"),
                    ("sources",["GEM","COD","GEMFIN"])
                ]
            ]
        }
    ]


def render_markdown(doc):
    lines=[f'# {doc["title"]}',doc["subtitle"]]
    for page in doc["pages"]:
        for section,*v in page:
            if section=="heading": lines+=["",f"## {v[0]}"]
            if section in ("para","callout"): lines+=["",("> " if section=="callout" else "")+v[0]]
            if section=="table":
                header,body=v
                lines+=["","| "+" | ".join(header)+" |","| "+" | ".join(["---"]*len(header))+" |"]
                lines+=["| "+" | ".join(row)+" |" for row in body]
            if section=="sources":
                for num,k in enumerate(v[0],1):
                    title,url,note=SOURCES[k]
                    lines+=["",f"{num}. {note} [{title}]({url})."]
    return "\n".join(lines)+"\n"


def add_link(paragraph, name, url):
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.opc.constants import RELATIONSHIP_TYPE as RT

    link=OxmlElement("w:hyperlink")
    link.set(qn("r:id"),paragraph.part.relate_to(url,RT.HYPERLINK,is_external=True))
    run=OxmlElement("w:r")
    properties=OxmlElement("w:rPr")
    color=OxmlElement("w:color")
    color.set(qn("w:val"),"147D73")
    properties.append(color)
    run.append(properties)
    label=OxmlElement("w:t")
    label.text=name
    run.append(label)
    link.append(run)
    paragraph._p.append(link)


def render_word(doc, out):
    from docx import Document
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Inches, Pt, RGBColor

    def color(hex_):
        return RGBColor.from_string(hex_)

    def shade(cell, fill):
        bg=OxmlElement("w:shd")
        bg.set(qn("w:fill"),fill)
        cell._tc.get_or_add_tcPr().append(bg)

    w=Document()
    w.core_properties.title=doc["title"]
    w.core_properties.subject=doc["series"]
    w.core_properties.author="Energy Underwriting Research"
    section=w.sections[0]
    section.left_margin=section.right_margin=Inches(.8)
    section.top_margin,section.bottom_margin=Inches(.67),Inches(.65)
    for name,size,fill,bold in [("Normal",10.7,"243C4E",False),("Title",36,"102944",True),
                               ("Heading 1",16,"102944",True),("Subtitle",12,"257066",False)]:
        style=w.styles[name]
        style.font.name="Aptos"
        style.font.size=Pt(size)
        style.font.color.rgb=color(fill)
        style.font.bold=bold
        style.paragraph_format.space_after=Pt(7)
    w.styles["Normal"].paragraph_format.line_spacing=1.16
    w.styles["Heading 1"].paragraph_format.space_before=Pt(12)
    header=section.header.paragraphs[0]
    h=header.add_run("ENERGY & INFRASTRUCTURE INVESTMENT UNDERWRITING")
    h.bold=True
    h.font.size=Pt(8)
    h.font.color.rgb=color("257066")
    footer=section.footer.paragraphs[0]
    footer.alignment=WD_ALIGN_PARAGRAPH.RIGHT
    run=footer.add_run("PORTFOLIO RESEARCH   /   ")
    run.font.size=Pt(8)
    field=OxmlElement("w:fldSimple")
    field.set(qn("w:instr"),"PAGE")
    footer._p.append(field)
    category=w.add_paragraph()
    k=category.add_run(doc["series"])
    k.bold=True
    k.font.size=Pt(9)
    k.font.color.rgb=color("147D73")
    w.add_paragraph(doc["title"],"Title")
    w.add_paragraph(doc["subtitle"],"Subtitle")
    for i,page in enumerate(doc["pages"]):
        if i: w.add_page_break()
        for key,*value in page:
            if key in ("heading","para","callout"):
                p=w.add_paragraph(value[0],"Heading 1" if key=="heading" else "Normal")
                if key=="callout":
                    p.runs[0].bold=True
                    p.runs[0].font.color.rgb=color("13665D")
                    p.paragraph_format.space_before=Pt(9)
            elif key=="table":
                titles,body=value
                table=w.add_table(rows=0,cols=len(titles))
                table.autofit=True
                for j,row in enumerate([titles,*body]):
                    for cell,v in zip(table.add_row().cells,row):
                        p=cell.paragraphs[0]
                        r=p.add_run(v)
                        r.bold=(j==0)
                        p.paragraph_format.space_before=Pt(3)
                        p.paragraph_format.space_after=Pt(3)
                        shade(cell,"1D5364" if j==0 else "E9F4F1" if j%2 else "F4F7F7")
                        if j==0: r.font.color.rgb=color("FFFFFF")
            elif key=="sources":
                for num,k in enumerate(value[0],1):
                    title,url,note=SOURCES[k]
                    p=w.add_paragraph()
                    p.paragraph_format.space_after=Pt(2)
                    p.add_run(f"[{num}] ")
                    add_link(p,title,url)
                    p.add_run(f". {note}")
    w.save(out)


def deal_report(m):
    d=m["merger"][1]
    return f"""# ExxonMobil / Pioneer transaction analysis

**Historical transaction:** announced October 11, 2023 and closed May 3, 2024.  
**Historical consideration:** 2.3234 XOM shares for each Pioneer share. Announced enterprise value was $64.5bn and equity value was $59.5bn. At closing ExxonMobil issued 545m shares with an acquisition-date fair value of $63bn and assumed approximately $5bn of debt at fair value.

## Year 1 EPS bridge

| Metric | Modeled result |
| --- | ---: |
| Standalone XOM EPS | ${d["standalone"][0]:.2f} |
| Recurring pro forma EPS | ${d["eps"][0]:.2f} |
| Recurring Year 1 EPS change | {d["recurring"][0]:+.2%} |
| Year 1 EPS change including modeled one-time costs | {d["all_in"][0]:+.2%} |
| Year 3 recurring EPS change | {d["recurring"][2]:+.2%} |
| Year 1 EPS-neutral synergy run rate | {usd(d["breakeven"])} |

The model uses FY2023 stand-alone earnings with a hypothetical full-year close. It recognizes 50% of the modeled $2bn run-rate synergy in Year 1 and adds incremental depreciation on a $25bn modeled PP&E step-up over 15 years. The actual deal used stock. The Excel sensitivity separately explores cash consideration funded by debt and buyer cash. Figures model EPS mechanics and differ in scope from the adjusted SEC pro forma statements.

## Multiples and financing

Pioneer's announced EV equals **{m["precedent_pioneer"]:.2f}x** FY2022 EBITDA using the most recent publicly filed annual figures at announcement. The **{m["precedent_median"]:.2f}x** median covers Hess, Marathon Oil, Callon and PDC. The screen shows eight announcements. Endeavor and Encino lack a comparable public earnings denominator. Devon / Coterra contributes combined headline enterprise value. Platform size, basin mix and commodity cycles limit the comparison.

The optional five-year sponsor buyout counterfactual generates **{pct(m["lbo_irr"])} IRR** and **{m["lbo_multiple"]:.2f}x MOIC** with 3.0x initial debt, an 8% rate, excess cash sweep and 6.5x exit multiple. It illustrates capital structure and exit sensitivity for a separate acquisition structure. The historical transaction did not use this structure.

## Sources

- [SEC announcement]({SOURCES["DEAL"][1]})
- [SEC close release]({SOURCES["CLOSE"][1]})
- [ExxonMobil 2024 Form 10-K, Note 21]({SOURCES["XOM24"][1]})
- [ExxonMobil FY2023 Form 10-K]({SOURCES["XOM23"][1]})
- [Pioneer FY2023 Form 10-K]({SOURCES["PXD23"][1]})
- [Precedent and accounting source register](../data/sources.json)
"""


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("metrics",type=Path)
    p.add_argument("--output",type=Path,default=ROOT/"research")
    args=p.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    metrics=json.loads(args.metrics.read_text())
    for doc in documents(metrics):
        (args.output/(doc["slug"]+".md")).write_text(render_markdown(doc))
        render_word(doc,args.output/(doc["slug"]+".docx"))
    (args.output/"Transaction_Analysis_Exxon_Pioneer.md").write_text(deal_report(metrics))
