import fs from 'node:fs/promises';
import path from 'node:path';
import { Workbook, SpreadsheetFile } from '@oai/artifact-tool';

const [source, target] = process.argv.slice(2);
const definitions = JSON.parse(await fs.readFile(source, 'utf8'));
const formats = { num:'#,##0;(#,##0);"-"', total:'#,##0;(#,##0);"-"', int:'0',
  price:'0.00;(0.00);"-"', pct:'0.0%;(0.0%);"-"', multiple:'0.00"x"', ratio:'0.0000', date:'yyyy-mm-dd' };

await fs.mkdir(target, { recursive: true });
for (const [name, sheets] of Object.entries(definitions)) {
  const workbook = Workbook.create();
  for (const sheetName of Object.keys(sheets)) workbook.worksheets.add(sheetName);
  for (const [sheetName, cells] of Object.entries(sheets)) {
    const sheet = workbook.worksheets.getItem(sheetName);
    sheet.showGridLines = false;
    sheet.getRange('A:A').format.columnWidth = 47;
    sheet.getRange('B:AA').format.columnWidth = 16;
    if (['Overview','Inputs','Terms','Sources Uses'].includes(sheetName)) {
      sheet.getRange('C:C').format.columnWidth = 85;
    }
    if (sheetName === 'Sources') {
      sheet.getRange('A:A').format.columnWidth = 14;
      sheet.getRange('B:B').format.columnWidth = 44;
      sheet.getRange('C:D').format.columnWidth = 80;
    }
    sheet.freezePanes.freezeRows(4);
    for (const [address, [value, style]] of Object.entries(cells)) {
      const cell = sheet.getRange(address);
      if (typeof value === 'string' && value.startsWith('=')) cell.formulas = [[value]];
      else cell.values = [[value]];
      const [format, sourceKind] = style.split('_');
      if (formats[format]) cell.setNumberFormat(formats[format]);
      if (sourceKind === 'input') {
        cell.format.fill = '#EDF3FF';
        cell.format.font.color = '#174AA4';
      } else if (sourceKind === 'fact') cell.format.font.color = '#157166';
      if (style === 'head') {
        cell.format.fill = '#1D5364';
        cell.format.font.color = '#FFFFFF';
        cell.format.font.bold = true;
      }
      if (style === 'total') {
        cell.format.fill = '#E2F2ED';
        cell.format.font.bold = true;
      }
    }
    for (const [r, fill, color, size] of [[1,'#102944','#FFFFFF',17],[2,'#EDF5F8','#3A566A',11]]) {
      const banner = sheet.getRange(`A${r}:E${r}`);
      banner.merge();
      banner.format.fill = fill;
      banner.format.font.color = color;
      banner.format.font.size = size;
      banner.format.rowHeight = r === 1 ? 33 : 23;
    }
  }
  const output = await SpreadsheetFile.exportXlsx(workbook);
  await output.save(path.join(target, name + '.xlsx'));
}
