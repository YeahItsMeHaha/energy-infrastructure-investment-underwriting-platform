"""Excel formula definitions shared by the Office export backends."""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
INPUTS = json.loads((DATA / "assumptions.json").read_text())
SOURCES = json.loads((DATA / "sources.json").read_text())
CASES = ["Downside", "Base", "Upside"]


def rows(file):
    with (DATA / file).open(newline="") as stream:
        return list(csv.DictReader(stream))


def col(index):
    number = index + 1
    letters = ""
    while number:
        number, remainder = divmod(number - 1, 26)
        letters = chr(65 + remainder) + letters
    return letters


class Book:
    def __init__(self):
        self.sheets = {}

    def tab(self, name, title, subtitle, headings):
        sheet = self.sheets[name] = {}
        self.put(sheet, "A1", title, "title")
        self.put(sheet, "A2", subtitle, "sub")
        for i, heading in enumerate(headings):
            self.put(sheet, f"{col(i)}4", heading, "head")
        return sheet

    @staticmethod
    def put(sheet, cell, value, style="num"):
        sheet[cell] = [value, style]

    def line(self, sheet, number, label, value, style="num", note=None):
        self.put(sheet, f"A{number}", label, "label")
        self.put(sheet, f"B{number}", value, style)
        if note:
            self.put(sheet, f"C{number}", note, "text")

    def source_tab(self, keys):
        sheet = self.tab("Sources", "Source register", "Filing and market evidence used in this workbook", ["ID", "Publication", "Link", "Scope"])
        for i, key in enumerate(keys, 5):
            for j, value in enumerate((key, *SOURCES[key])):
                self.put(sheet, f"{col(j)}{i}", value, "text")


def eq_book():
    from .equity import equity_book
    return equity_book()


def main():
    from .export import export_all
    from .transaction import deal_book
    from .project import project_book
    export_all({"A_ExxonMobil_Equity":eq_book(),"B_Exxon_Pioneer_Merger":deal_book(),"C_Gemini_Project_Finance":project_book()})


if __name__ == "__main__":
    main()
