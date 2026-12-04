"""Generate the analyst deliverables from the reconciled workbook results."""
import argparse
import json
from pathlib import Path

from .workbooks import INPUTS, ROOT, SOURCES


def pct(v):
    return f"{v:.1%}"


def usd(v):
    return f"${v:,.0f}m"


def documents(m):
    eq=m["equity"]
    pf=m["project"]
    e,p=eq[1],pf[1]
    close=INPUTS["equity"]["close"]
    eq_rows=[[case,f'${point["value"]:.2f}',f'{point["value"]/close-1:+.1%}'] for case,point in zip(["Downside","Base","Upside"],eq)]
    pf_rows=[[case,f'{point["dscr"]:.2f}x',f'{point["llcr"]:.2f}x',pct(point["irr"]),
              str(point["breach_years"])] for case,point in zip(["Downside","Base","Upside"],pf)]
    return [
        {
            "slug":"Equity_Research_ExxonMobil","series":"PUBLIC EQUITY RESEARCH","title":"ExxonMobil",
            "subtitle":"FY2024 valuation case | NYSE: XOM",
            "pages":[
                [
                    ("callout",f"Historical stance: Watchlist at ${close:.2f}. The base DCF is ${e['value']:.2f} per share, {e['value']/close-1:+.1%} to the December 2024 close. The trading comparisons imply ${m['peer_ev_value']:.2f}–${m['peer_pe_value']:.2f}. The range supports patience at the reference price."),
                    ("heading","Operating earnings weakened despite higher FY2024 sales"),
                    ("para","Operating sales rose to $339.2bn from $334.7bn in FY2023, while common net income fell to $33.7bn from $36.0bn. The EBIT proxy declined from $53.6bn to $49.9bn as cash costs rose. FY2024 operating cash flow was $55.0bn, and $27.4bn remained after cash PP&E additions and investments/advances. Dividends and repurchases together used $36.3bn. [1]"),
                    ("table",["USD billions except margins","2022A","2023A","2024A"],[
                        ["Operating sales","398.7","334.7","339.2"],["Common net income","55.7","36.0","33.7"],
                        ["Cash from operations","76.8","55.4","55.0"],["Cash after modeled reinvestment","55.3","30.5","27.4"],
                        ["EBIT proxy / operating sales","19.7%","16.0%","14.7%"]]),
                    ("heading","Investment thesis and catalysts"),
                    ("para","Permian and Guyana volume growth can support the earnings base through a weaker commodity cycle. In FY2024, the two regions contributed most of the company's production growth. Verify the thesis through realized production, unit costs, capex intensity and operating cash flow. Track Pioneer integration milestones and Guyana project ramp-up as catalysts. [1]"),
                    ("heading","What could change the call"),
                    ("para","A sustained EBIT margin well below the 15%–16% base path would compress free cash flow and reduce repurchase capacity. Refining margins, oil and gas realizations, drilling productivity and project timing matter more than modest sales growth on its own. The model links repurchases to available cash after debt repayments and dividends.")
                ],
                [
                    ("heading","Valuation and scenario range"),
                    ("table",["Scenario","DCF per share","vs. $107.57 close"],eq_rows),
                    ("para",f"The {pct(e['wacc'])} WACC uses the 4.58% 10-year Treasury observation, 0.90 levered beta assumption, a 5.0% risk premium assumption and market equity weighting. The model applies 2.25% perpetuity growth and normalizes terminal reinvestment at 20% of NOPAT. Terminal value accounts for {pct(e['terminal_weight'])} of base-case enterprise value. [1, 2, 5]"),
                    ("para",f"Chevron and ConocoPhillips provide a small cross-section. Median EV/EBITDA implies ${m['peer_ev_value']:.2f} and median P/E implies ${m['peer_pe_value']:.2f}. ConocoPhillips has a higher upstream concentration, and FY2024 trailing results contain different amounts of acquisition-period earnings. Treat the result as a cross-check and avoid averaging the methods mechanically. [2–4]"),
                    ("heading","Model conventions and monitoring"),
                    ("para","Excel links operating drivers to working capital, PP&E, debt, dividends and buybacks. Historical cash includes restricted cash. The DCF uses unrestricted cash in the equity bridge and book NCI as a fair-value proxy. Affiliate earnings are retained in the operating proxy. The historical reference price and fiscal statements have different publication dates, so this is a retrospective fiscal-year valuation with no point-in-time trading claim."),
                    ("heading","Sources"),
                    ("sources",["XOM24","PRICE","CVX24","COP24","UST","XOM23"])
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
                    ("heading","Cash flow and documentation scope"),
                    ("para","Annual CFADS deducts operating expense, unlevered cash taxes, maintenance and augmentation capex. The model nets charging and round-trip losses from delivered solar and caps annual throughput using storage energy and availability. It assumes no merchant tail, hourly arbitrage, interest tax shield, tax-credit clawback, or separate tax-equity allocation. DSCR measures cash generation before reserve draws. LLCR discounts only loan-life CFADS."),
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

Pioneer's announced EV equals **{m["precedent_pioneer"]:.2f}x** retrospective FY2023 EBITDA proxy versus a **{m["precedent_median"]:.2f}x** median for Hess and Marathon Oil using the same fiscal denominator. The Endeavor transaction contributes headline value only because a comparable public denominator was unavailable. Platform size, basin mix, corporate scope and production mix limit the sample's use as a price benchmark.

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
