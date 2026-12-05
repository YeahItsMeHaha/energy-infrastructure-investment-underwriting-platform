"""Build the public capital-markets dashboard and a reproducible SQLite data mart."""
import argparse
from html import escape
import json
from pathlib import Path
import sqlite3

import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import statsmodels.api as sm

from .validation import verify_books
from .workbooks import DATA, ROOT, SOURCES


def market_data(db):
    source_columns={"observation_date":"date","DCOILWTICO":"wti","DHHNGSP":"henry_hub","DGS10":"treasury_10y"}
    df=pd.read_csv(DATA/"market_daily.csv",na_values=["."],dtype={"observation_date":"string"}).rename(columns=source_columns)
    if df.columns.tolist()!=list(source_columns.values()) or df.date.duplicated().any():
        raise ValueError("FRED snapshot has unexpected columns or duplicate dates.")
    dates=pd.to_datetime(df.date,format="%Y-%m-%d",errors="raise")
    if not dates.is_monotonic_increasing or dates.min().year!=2020 or dates.max().year!=2024:
        raise ValueError("Expected a dated, sorted 2020–2024 snapshot.")
    db.parent.mkdir(parents=True,exist_ok=True)
    with sqlite3.connect(db) as con:
        con.executescript("DROP VIEW IF EXISTS market_returns; DROP VIEW IF EXISTS market_monthly; DROP TABLE IF EXISTS market_daily;")
        con.executescript("CREATE TABLE market_daily (date TEXT NOT NULL PRIMARY KEY, wti REAL, henry_hub REAL, treasury_10y REAL);")
        df.to_sql("market_daily",con,if_exists="append",index=False)
        con.executescript((ROOT/"src/market.sql").read_text())
        monthly=pd.read_sql("SELECT * FROM market_monthly ORDER BY month",con)
        returns=pd.read_sql("SELECT * FROM market_returns ORDER BY month",con).dropna()
    if len(monthly)!=60 or len(returns)!=59:
        raise ValueError("Unexpected market-month coverage.")
    return monthly,returns


def build(output,db,offline):
    monthly,returns=market_data(db)
    m=verify_books(ROOT/"models")
    x=sm.add_constant(returns[["gas_return_pct","rate_change_bps"]])
    result=sm.OLS(returns["wti_return_pct"],x).fit(cov_type="HAC",cov_kwds={"maxlags":3})
    colors=["#147D73","#315F9A","#9C5F39"]
    labels=[("WTI spot","USD/bbl","wti", "wti_days"),("Henry Hub spot","USD/MMBtu","henry_hub","gas_days"),
            ("U.S. Treasury 10-year","%","treasury_10y","treasury_days")]
    fig=make_subplots(rows=3,cols=1,shared_xaxes=True,vertical_spacing=.073,subplot_titles=[x[0] for x in labels])
    for i,(name,unit,key,days) in enumerate(labels,1):
        fig.add_trace(go.Scatter(x=monthly.month+"-01",y=monthly[key],name=name,
            customdata=monthly[[days]],line={"color":colors[i-1],"width":2.5},
            hovertemplate=f"{name} %{{y:.2f}} {unit}<br>%{{x|%b %Y}} · %{{customdata[0]}} days<extra></extra>"),row=i,col=1)
        fig.update_yaxes(title_text=unit,gridcolor="#DFE9EC",row=i,col=1)
    fig.update_layout(height=640,showlegend=False,margin=dict(t=32,r=25,b=36,l=72),paper_bgcolor="white",
                      plot_bgcolor="white",font={"family":"Arial","color":"#17354C"},hovermode="x")
    fig.update_xaxes(type="date",showgrid=False)
    chart=fig.to_html(full_html=False,include_plotlyjs=True if offline else "cdn",div_id="market-chart",
                      config={"displaylogo":False,"responsive":True,"modeBarButtonsToRemove":["lasso2d","select2d"]})
    payload=json.dumps(monthly.to_csv(index=False)).replace("<","\\u003c")
    snapshots=[(f'{monthly[key].iloc[-1]:.2f}',unit,name) for name,unit,key,_ in labels]
    cards="".join(f'<div><span>{name}</span><strong>{value}</strong><small>{unit}</small></div>' for value,unit,name in snapshots)
    intervals=result.conf_int()
    coeff=[]
    for key,label in [("gas_return_pct","Henry Hub return • per 1 percentage point"),("rate_change_bps","10-year yield change • per 1 basis point")]:
        lo,hi=intervals.loc[key]
        coeff.append(f"<tr><th>{label}</th><td>{result.params[key]:+.3f}</td><td>{lo:+.3f} to {hi:+.3f}</td></tr>")
    links=" · ".join(f'<a href="{SOURCES[k][1]}">{escape(SOURCES[k][0])}</a>' for k in ("WTI","HH","UST"))
    snippets=[
        ("Public equity","ExxonMobil",f"${m['equity'][1]['value']:.2f} per share","Base DCF, 4 Dec 2026 reference","A_ExxonMobil_Equity.xlsx"),
        ("Strategic M&A","ExxonMobil / Pioneer",f"{m['merger'][1]['recurring'][0]:+.1%} EPS","Year 1 recurring, modeled","B_Exxon_Pioneer_Merger.xlsx"),
        ("Project credit","Gemini Solar + Storage",f"{m['project'][1]['dscr']:.2f}× DSCR","Minimum base loan-life coverage","C_Gemini_Project_Finance.xlsx")
    ]
    model_base="https://github.com/YeahItsMeHaha/energy-infrastructure-investment-underwriting-platform/raw/refs/heads/main/models/"
    models="".join(f'<article><p class="kicker">{area}</p><h3>{name}</h3><strong>{value}</strong><p>{note}</p><a href="{model_base}{file}">Download Excel model →</a></article>' for area,name,value,note,file in snippets)
    style="""
    :root{color-scheme:light;--ink:#112e44;--muted:#415c6b;--line:#d9e5e7;--teal:#147d73}
    *{box-sizing:border-box}body{margin:0;color:var(--ink);background:#f5f9fa;font:16px/1.55 Arial,sans-serif}
    header{background:#102944;color:#fff;padding:50px max(6vw,20px) 44px}
    header .kicker{color:#83dbca}header h1{font-size:clamp(2.15rem,6vw,4.3rem);margin:10px 0;line-height:1.04;letter-spacing:-.045em}
    header p{max-width:720px;margin:15px 0 0;color:#d6e7ee}main{max-width:1190px;margin:auto;padding:30px 25px 65px}
    h2{font-size:1.55rem;letter-spacing:-.03em;margin:0 0 8px}h3{font-size:1.17rem;margin:4px 0}.muted,small{color:var(--muted)}
    .kicker{font-size:.76rem;letter-spacing:.13em;text-transform:uppercase;font-weight:bold;margin:0;color:var(--teal)}
    .metrics,.models{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px}
    .metrics>div,.models>article,.panel{border:1px solid var(--line);border-radius:8px;background:white;padding:20px}
    .metrics span{display:block;font-size:.92rem}.metrics strong,.models strong{display:block;font-size:2rem;line-height:1.15}
    section{margin-top:28px}.panel{margin-top:18px}.row{display:flex;flex-wrap:wrap;gap:10px;margin:13px 0}
    button{border:1px solid #99b8bb;border-radius:5px;background:#f5f9fa;color:var(--ink);padding:8px 12px;cursor:pointer;font:inherit}
    button[aria-pressed=true]{background:#12675f;border-color:#12675f;color:#fff}button:focus-visible,a:focus-visible{outline:3px solid #315f9a;outline-offset:2px}
    a{color:#095f58;text-underline-offset:3px}.chart{margin:0 -7px}table{width:100%;border-collapse:collapse;text-align:left}
    th,td{padding:10px 8px;border-bottom:1px solid var(--line);vertical-align:top}tbody th{font-weight:normal}
    footer{border-top:1px solid var(--line);margin-top:29px;padding-top:18px;color:var(--muted)}
    @media(max-width:700px){.metrics,.models{grid-template-columns:1fr}main{padding:18px 12px 45px}.panel{padding:12px}.chart{margin:0 -8px}}
    """
    html=f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Capital Markets | Energy Underwriting</title><style>{style}</style></head><body>
    <header><p class="kicker">Energy &amp; Infrastructure Investment Underwriting</p><h1>Capital Markets Dashboard</h1>
    <p>U.S. oil, gas and Treasury rates. Explore the 2020–2024 historical market window behind the underwriting case studies.</p></header>
    <main><section aria-label="December 2024 monthly averages"><h2>December 2024 monthly averages</h2><div class="metrics">{cards}</div></section>
    <section class="panel"><h2>Commodities and borrowing conditions</h2><p class="muted">Calendar-month averages of available daily observations. Select a period or drag to zoom.</p>
    <div class="row" id="periods"><button data-start="2020-01-01" aria-pressed="true" type="button">2020–24</button><button data-start="2022-01-01" aria-pressed="false" type="button">2022–24</button><button data-start="2024-01-01" aria-pressed="false" type="button">2024</button><button id="csv" type="button">Download monthly CSV</button></div>
    <div class="chart">{chart}</div><p class="muted">{links}</p></section>
    <section class="panel"><h2>Monthly WTI co-movement</h2><p>OLS of the month-over-month WTI percentage change. {int(result.nobs)} complete months, R² {result.rsquared:.3f}, HAC intervals with three lags. Estimates describe in-sample association.</p>
    <table><thead><tr><th>Explanatory variable</th><th>WTI change (pp)</th><th>95% confidence interval</th></tr></thead><tbody>{''.join(coeff)}</tbody></table></section>
    <section><h2>Underwriting cases</h2><div class="models">{models}</div></section>
    <footer>The market charts use the 2020–2024 archive. The equity case uses the December 2026 valuation snapshot. Merger and project models have their own source cutoffs.
    <a href="https://github.com/YeahItsMeHaha/energy-infrastructure-investment-underwriting-platform">Project source and reports</a>.</footer></main>
    <script>
    document.querySelectorAll('[data-start]').forEach(button=>button.addEventListener('click',()=>{{
      Plotly.relayout('market-chart',{{'xaxis3.range':[button.dataset.start,'2024-12-31']}});
      document.querySelectorAll('[data-start]').forEach(item=>item.setAttribute('aria-pressed',String(item===button)));
    }}));
    document.getElementById('csv').addEventListener('click',()=>{{
      const href=URL.createObjectURL(new Blob([{payload}],{{type:'text/csv'}}));
      const a=document.createElement('a'); a.href=href; a.download='market_monthly.csv'; a.click();
      setTimeout(()=>URL.revokeObjectURL(href),1000);
    }});
    </script></body></html>"""
    output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(html)
    print(f"Built {output.name}, {len(monthly)} monthly observations, {int(result.nobs)} regression rows.")


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--output",type=Path,default=ROOT/"docs/index.html")
    parser.add_argument("--db",type=Path,default=ROOT/"build/market.sqlite")
    parser.add_argument("--offline",action="store_true",help="Embed Plotly JavaScript for an offline HTML file.")
    args=parser.parse_args()
    build(args.output,args.db,args.offline)
