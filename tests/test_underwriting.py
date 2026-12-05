import shutil
import subprocess

from openpyxl import load_workbook
import pytest

from src.dashboard import market_data
from src.export import write_xlsxwriter
from src.project import project_book
from src.transaction import deal_book
from src.validation import equity_case, merger_case, project_case, verify_books
from src.equity_validation import value_publication_cutoffs
from src.workbooks import ROOT, eq_book


def test_released_workbooks_and_crosscheck():
    metrics = verify_books(ROOT / "models")
    assert metrics["equity"][0]["value"] < metrics["equity"][1]["value"] < metrics["equity"][2]["value"]
    assert metrics["merger"][1]["recurring"][0] < 0 < metrics["merger"][1]["recurring"][2]
    assert metrics["project"][0]["dscr"] < 1 < metrics["project"][1]["dscr"]
    assert metrics["project"][1]["binding"] == "LLCR"
    assert metrics["peer_ev_value"] == pytest.approx(117.49044475)
    assert metrics["peer_pe_value"] == pytest.approx(140.345898)
    assert metrics["structure"]["idc"] == pytest.approx(36.95943416)
    assert metrics["structure"]["sponsor_irr"] < metrics["project"][1]["irr"]
    assert metrics["flip_year"] == 7


def test_source_and_formula_provenance():
    files = list(sorted((ROOT / "models").glob("*.xlsx")))
    assert len(files) == 3
    expected = [("DCF","B31"),("Accretion","B18"),("Waterfall","B43")]
    for path,(sheet, cell) in zip(files,expected):
        workbook = load_workbook(path,read_only=True)
        try:
            assert workbook[sheet][cell].data_type == "f"
            assert workbook["Sources"]["C5"].value is not None
            formulas = [c.value for ws in workbook for row in ws for c in row if c.data_type == "f"]
            assert len(formulas) > 100
            assert max(map(len, formulas)) <= 8192
        finally:
            workbook.close()


def test_economic_behaviors():
    value_publication_cutoffs()
    assert equity_case(1, oil_shock=10)["value"] > equity_case(1)["value"]
    assert equity_case(1)["wacc"] > .05
    assert merger_case(0)["recurring"][0] < merger_case(2)["recurring"][0]
    assert merger_case(1,.40)["new_shares"] < merger_case(1)["new_shares"]
    assert project_case(0)["debt"] == project_case(2)["debt"]
    assert project_case(0)["lock_years"] > project_case(1)["lock_years"]
    assert project_case(1)["debt_balance"][-1] == pytest.approx(0,abs=1e-6)


def test_sql_market_daily_tieout(tmp_path):
    monthly, returns = market_data(tmp_path / "market.sqlite")
    assert len(returns) == 59
    assert monthly.month.iloc[0] == "2020-01"
    assert monthly.month.iloc[-1] == "2024-12"
    assert monthly.iloc[-1].wti == pytest.approx(70.12, abs=.02)
    assert monthly.wti_days.min() > 10


@pytest.mark.parametrize(("case","cash_mix"),[(1,.30),(3,.60)])
def test_open_workbook_scenarios(tmp_path,case,cash_mix):
    soffice = shutil.which("soffice")
    if not soffice:
        pytest.skip("Workbook scenario test requires LibreOffice.")
    raw,cache=tmp_path/"raw",tmp_path/"cached"
    raw.mkdir()
    cache.mkdir()
    changes=[
        ("A_ExxonMobil_Equity",eq_book(),[("Drivers","B5",case)]),
        ("B_Exxon_Pioneer_Merger",deal_book(),[("Terms","B28",case),("Terms","B27",cash_mix)]),
        ("C_Gemini_Project_Finance",project_book(),[("Inputs","B5",case)])
    ]
    for name,book,edits in changes:
        for sheet,cell,value in edits:
            book.sheets[sheet][cell][0]=value
        write_xlsxwriter(book.sheets,raw/(name+".xlsx"))
    cmd=[soffice,f"-env:UserInstallation={(tmp_path/'profile').as_uri()}","--headless","--convert-to","xlsx:Calc MS Excel 2007 XML","--outdir",str(cache)]
    subprocess.run([*cmd,*map(str,raw.glob("*.xlsx"))],check=True,timeout=80,capture_output=True)
    verify_books(cache,case-1,cash_mix)
