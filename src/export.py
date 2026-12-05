"""Export native formulas and populate caches from an independent spreadsheet engine."""
import argparse
import json
import shutil
import subprocess
import tempfile
from pathlib import Path
from zipfile import ZipFile

import xlsxwriter
from xlsxwriter.utility import xl_cell_to_rowcol

from .workbooks import ROOT

NUM = '#,##0;(#,##0);"-"'
NUMBER_FORMATS = {
    "num": NUM, "total": NUM, "int": "0", "price": '#,##0.00;(#,##0.00);"-"',
    "pct": '0.0%;(0.0%);"-"', "multiple": '0.00"x"', "ratio": "0.0000", "date": "yyyy-mm-dd",
}
MAIN = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"


def write_xlsxwriter(spec, file):
    with xlsxwriter.Workbook(file) as workbook:
        workbook.set_properties({"title": file.stem, "author": "Energy Underwriting Research", "category": "Financial model"})
        formats = {}
        for key in (*NUMBER_FORMATS, "text", "head", "sub", "title", "label"):
            base = {"font_name": "Aptos", "font_size": 10, "font_color": "#163047", "valign": "vcenter"}
            if key in NUMBER_FORMATS:
                base["num_format"] = NUMBER_FORMATS[key]
            if key == "title":
                base.update(bg_color="#102944", font_color="#FFFFFF", bold=True, font_size=17)
            elif key == "sub":
                base.update(bg_color="#EDF5F8", font_color="#3A566A", font_size=11)
            elif key == "head":
                base.update(bg_color="#1D5364", font_color="#FFFFFF", bold=True)
            elif key == "total":
                base.update(bg_color="#E2F2ED", bold=True, top=1, top_color="#B6D8CE")
            formats[key] = workbook.add_format(base)
            formats[key+"_input"] = workbook.add_format({**base,"font_color":"#174AA4","bg_color":"#EDF3FF"})
            formats[key+"_fact"] = workbook.add_format({**base,"font_color":"#157166"})
        formats["fact"] = formats["num_fact"]
        first = True
        for name, cells in spec.items():
            ws = workbook.add_worksheet(name)
            ws.hide_gridlines(2)
            ws.set_tab_color("#02A287" if first else "#28536F")
            ws.freeze_panes(4,1)
            ws.set_column("A:A",46)
            ws.set_column("B:AA",16)
            if name in ("Overview","Inputs","Terms","Sources Uses"):
                ws.set_column("C:C",89)
            if name == "Sources":
                ws.set_column("A:A",14)
                ws.set_column("B:B",45)
                ws.set_column("C:C",72)
                ws.set_column("D:D",76)
            ws.set_row(0,34)
            ws.set_row(1,23)
            ws.set_row(3,22)
            for address, (value, style) in cells.items():
                if address in ("A1","A2"):
                    row, _ = xl_cell_to_rowcol(address)
                    ws.merge_range(row,0,row,4,value,formats[style])
                elif isinstance(value,str) and value.startswith("="):
                    ws.write_formula(address,value,formats[style], "")
                elif isinstance(value,str) and value.startswith("https://"):
                    ws.write_url(address,value,formats[style],"Open public source")
                else:
                    ws.write(address,value,formats[style])
            controls = {"Drivers":"B5","Terms":"B28","Inputs":"B5"}
            if name in controls:
                ws.data_validation(controls[name],{"validate":"integer","criteria":"between","minimum":1,"maximum":3,
                                                    "input_title":"Scenario","input_message":"1 Downside, 2 Base, 3 Upside"})
            if name == "Terms":
                ws.data_validation("B27",{"validate":"decimal","criteria":"between","minimum":0,"maximum":1})
            if name == "DCF":
                ws.conditional_format("B38:F42",{"type":"3_color_scale","min_color":"#F6C7BF","mid_color":"#FFFFFF","max_color":"#9BDBC6"})
            if name in ("Sensitivity","Commodity"):
                ws.conditional_format("B5:"+("G9" if "G4" in cells else "F9"),{"type":"3_color_scale","min_color":"#F6C7BF","mid_color":"#FFFFFF","max_color":"#9BDBC6"})
            if name == "Checks":
                ws.conditional_format("B5:I10",{"type":"cell","criteria":"not between","minimum":-1e-6,"maximum":1e-6,
                                                           "format":workbook.add_format({"bg_color":"#F8D7D1","font_color":"#9C2415"})})
            first = False


def merge_formula_caches(original, evaluated, destination):
    """Copy only formula result values and types; preserve native source workbook semantics."""
    from lxml import etree

    ns = {"s": MAIN}
    tag = lambda name: f"{{{MAIN}}}{name}"
    with ZipFile(original) as source, ZipFile(evaluated) as calc, ZipFile(destination, "w") as out:
        for part in source.infolist():
            data = source.read(part)
            if part.filename.startswith("xl/worksheets/sheet") and part.filename.endswith(".xml"):
                initial = etree.fromstring(data)
                updated = etree.fromstring(calc.read(part.filename))
                cells = {c.get("r"): c for c in updated.xpath(".//s:c[s:f]",namespaces=ns)}
                for c in initial.xpath(".//s:c[s:f]",namespaces=ns):
                    evaluated_cell = cells.get(c.get("r"))
                    if evaluated_cell is None:
                        continue
                    cv = evaluated_cell.find(tag("v"))
                    if cv is None:
                        continue
                    existing = c.find(tag("v"))
                    if existing is None:
                        existing = etree.SubElement(c,tag("v"))
                    existing.text = cv.text
                    if evaluated_cell.get("t") in ("s","inlineStr"):
                        if evaluated_cell.get("t") == "s":
                            shared = etree.fromstring(calc.read("xl/sharedStrings.xml"))
                            si = shared[int(cv.text)]
                            existing.text = "".join(si.xpath(".//s:t/text()",namespaces=ns))
                        c.set("t","str")
                    elif evaluated_cell.get("t"):
                        c.set("t",evaluated_cell.get("t"))
                    elif "t" in c.attrib:
                        del c.attrib["t"]
                data = etree.tostring(initial, encoding="UTF-8", xml_declaration=True)
            out.writestr(part,data)


def export_all(books):
    parser = argparse.ArgumentParser()
    parser.add_argument("--output",type=Path,default=ROOT/"models")
    parser.add_argument("--spec-only",type=Path,help="Write the worksheet specification for the Artifact Tool backend.")
    parser.add_argument("--no-cache",action="store_true")
    options = parser.parse_args()
    spec = {name:b.sheets for name,b in books.items()}
    if options.spec_only:
        options.spec_only.write_text(json.dumps(spec))
        return
    options.output.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="energy-models-") as tmp:
        folder = Path(tmp)
        original, cached = folder/"author", folder/"cache"
        original.mkdir()
        cached.mkdir()
        for name,definition in spec.items():
            write_xlsxwriter(definition, original/f"{name}.xlsx")
        soffice = shutil.which("soffice")
        if options.no_cache:
            for item in original.iterdir():
                shutil.copyfile(item,options.output/item.name)
            return
        if not soffice:
            raise SystemExit("Install LibreOffice or pass --no-cache to generate formulas for desktop Excel.")
        subprocess.run([soffice,"--headless","--convert-to",'xlsx:Calc MS Excel 2007 XML',"--outdir",str(cached),
                        *map(str, sorted(original.glob("*.xlsx")))],check=True)
        for item in original.iterdir():
            merge_formula_caches(item,cached/item.name,options.output/item.name)
