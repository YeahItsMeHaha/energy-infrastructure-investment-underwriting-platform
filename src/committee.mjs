import fs from 'node:fs/promises';
import path from 'node:path';
import { Presentation, PresentationFile } from '@oai/artifact-tool';

const [metricsPath, sourcePath, output, preview] = process.argv.slice(2);
const m = JSON.parse(await fs.readFile(metricsPath, 'utf8'));
const sources = JSON.parse(await fs.readFile(sourcePath, 'utf8'));
const deck = Presentation.create({ slideSize: { width: 1280, height: 720 } });
const ink = '#102944', teal = '#147D73', dim = '#486578', faint = '#DCE9EC';
const white = '#FFFFFF', light = '#F1F8F8', rust = '#AA533B';
const p = (x, d=1) => (x*100).toFixed(d)+'%';
const signed = x => (x>=0 ? '+' : '−')+(Math.abs(x)*100).toFixed(1)+'%';
const money = x => '$'+x.toFixed(2);
const millions = x => '$'+Math.abs(x).toFixed(0)+'m';
const times = x => x.toFixed(2)+'x';
const [ed, eb, eu] = m.equity;
const [, mb] = m.merger;
const [pd,pb] = m.project;
const quote = 162.30;

function type(slide, text, left, top, width, height, size, color=ink, bold=false) {
  const shape = slide.shapes.add({ name:text.slice(0,42), geometry:'textbox',
    position:{left,top,width,height}, fill:'none', line:{fill:'none',width:0} });
  shape.text = text;
  shape.text.style = { typeface:'Aptos', fontSize:size, color, bold, verticalAlignment:'middle',
    insets:{left:0,right:0,top:0,bottom:0} };
  return shape;
}

function notes(slide, text, keys=[]) {
  slide.speakerNotes.text = [text,...keys.map(k=>sources[k][0]+'  '+sources[k][1])].join('\n');
}

function page(tag,title, subtitle) {
  const slide = deck.slides.add();
  slide.background.fill=white;
  type(slide,tag,68,48,1135,25,18,teal,true);
  type(slide,title,68,84,1150,62,47,ink,true);
  type(slide,subtitle,68,153,1140,41,22,dim);
  type(slide,'ENERGY & INFRASTRUCTURE UNDERWRITING',68,674,750,20,14,dim,true);
  type(slide,String(deck.slides.items.length).padStart(2,'0'),1160,674,48,20,14,teal,true);
  return slide;
}

function paired(slide, label, body, x, y, width=520) {
  type(slide,label,x,y,width,34,25,teal,true);
  type(slide,body,x,y+42,width,72,23,ink);
}

function chart(slide,type_,categories,series,position,format, more={}) {
  return slide.charts.add(type_,{
    position,categories,series,hasLegend:series.length>1,
    legend:{position:'bottom'},
    yAxis:{numberFormatCode:format,majorGridlines:{style:'solid',fill:faint,width:1}},
    ...more
  });
}

const cover=deck.slides.add();
cover.background.fill=ink;
type(cover,'HISTORICAL PORTFOLIO CASES',72,75,1110,36,21,'#8CDCCD',true);
type(cover,'Energy & Infrastructure\nInvestment Underwriting',72,155,1136,190,62,white,true);
type(cover,'Investment Committee Review',76,372,1080,58,38,'#DAEEEF');
type(cover,'ExxonMobil equity  /  Pioneer transaction  /  Gemini credit',78,584,1100,42,24,'#CEE2E9');
notes(cover,'The equity reference is December 4, 2026 using the September 2026 10-Q available by that date. The merger uses FY2023 standalone earnings. Gemini is a hypothetical COD capital structure for a real asset.',['XOMQ','DEAL','GEM']);

const decision=page('COMMITTEE READOUT','Investment and credit decisions','Historical valuation, transaction underwriting and real-asset credit');
paired(decision,'ExxonMobil  /  Watchlist',`Base DCF ${money(eb.value)} per share. Trading comps imply ${money(m.peer_ev_value)}–${money(m.peer_pe_value)}.`,68,222,1000);
paired(decision,'Pioneer  /  Track synergy delivery',`Year 1 recurring dilution of ${p(Math.abs(mb.recurring[0]))}. EPS neutrality requires ${millions(mb.breakeven)} of annual run-rate synergies under modeled assumptions.`,68,350,1100);
paired(decision,'Gemini  /  Defer approval',`Sponsor IRR of ${p(pb.irr)} is below the 10% hurdle. Debt coverage falls to ${times(pd.dscr)} in the downside.`,68,478,1050);
notes(decision,'The slides cite underwriting outputs, not live securities views or a real credit decision.',['XOMQ','PRICE26','DEAL','GEM']);

const equity=page('PUBLIC EQUITY','ExxonMobil DCF trails the reference close','Implied USD per share against the December 4, 2026 reference');
chart(equity,'bar',['Downside','Base','Upside','Reference'],
  [{name:'USD/share',values:[ed.value,eb.value,eu.value,quote],fill:teal}],
  {left:69,top:219,width:735,height:380},'$0',{dataLabels:{showValue:false}});
paired(equity,`${p(1-eb.value/quote)} base DCF discount`,'Both pooled peer methods also imply values below the reference close.',850,225,335);
paired(equity,`${p(eb.terminal_weight)} terminal weight`,'Durable cash margins and reinvestment determine most of the upside.',850,386,335);
notes(equity,'DCF at 9.29% WACC and 2.25% terminal growth. The terminal reinvestment rate is 23% of normalized NOPAT. The risk-free rate is the prior public observation. Prices use unadjusted closes.',['XOMQ','XOM25','PRICE26','CVXQ','COPQ','RATE26']);

const deal=page('STRATEGIC M&A','Pioneer EPS turns positive in Year 3','Illustrative recurring EPS impact at the announced all-stock mix');
chart(deal,'bar',['Year 1','Year 2','Year 3'],[{name:'EPS impact',values:mb.recurring,fill:teal}],
  {left:68,top:216,width:728,height:383},'0.0%');
paired(deal,'$64.5bn announced EV','Pioneer holders received 2.3234 XOM shares per share at close.',845,228,345);
paired(deal,'$3.23bn synergy breakeven','The model adds PP&E depreciation and assumes a 50% synergy ramp in Year 1.',845,392,345);
notes(deal,'The announcement and closing valuation bases differ. The modeled full-year EPS uses FY2023 standalone income and a hypothetical full-year close. Year 1 all-in dilution includes modeled integration and fees.',['DEAL','CLOSE','XOM24','PXD23']);

const sizing=page('PROJECT FINANCE','The LLCR caps Gemini debt at $611m','Hypothetical COD term structure • Base sizing bounds in USD millions');
chart(sizing,'bar',['DSCR','LLCR','Gearing'],[{name:'Capacity',values:Object.values(pb.bounds),fill:teal}],
  {left:68,top:216,width:738,height:386},'$0');
paired(sizing,'1.45x opening LLCR','The combined sponsor and lender case uses 18-year debt at 6.25%.',852,229,330);
paired(sizing,'$625m initial equity','Funds installed costs, the upfront loan fee and the initial debt-service reserve.',852,392,335);
notes(sizing,'The 25-year NV Energy PPA tenor and asset capacity are disclosed. Pricing, cost, reserve, rate and debt structure are analyst assumptions. Actual published credit facilities cover multiple tranches.',['GEM','COD','GEMFIN']);

const risk=page('PROJECT FINANCE','Gemini downside breaches 1.00x','Loan-life DSCR on the same original debt schedule');
chart(risk,'line',Array.from({length:18},(_,i)=>String(i+1)),[
    {name:'Base',values:pb.dscr_curve,line:{fill:teal,width:3}},
    {name:'Downside',values:pd.dscr_curve,line:{fill:rust,width:3}},
    {name:'1.00x debt service',values:Array(18).fill(1),line:{fill:'#687E88',width:2}}
  ],{left:68,top:221,width:770,height:397},'0.00"x"');
paired(risk,'Year 12 augmentation','The modeled reserve covers the shortfall and distributions lock for one year.',865,230,326);
paired(risk,'3.7% downside equity IRR','Even the 9.2% upside IRR falls below the 10% sponsor hurdle.',865,398,326);
notes(risk,'The conditions combine lower solar output, higher curtailment, higher costs and lower battery availability. CFADS includes the scheduled battery augmentation spend.',['GEM','GEMFIN']);

const structure=page('PROJECT FINANCE','Gemini construction and tax equity','Hypothetical staged funding and after-tax investor distributions');
paired(structure,`${millions(m.structure.idc)} of capitalized construction interest`,
  'Eight construction quarters fund engineering and equipment. Cash draws and capitalized interest convert into the term debt at COD.',68,222,1115);
paired(structure,`${millions(m.structure.tax_equity)} tax-equity contribution`,
  `The investor funds at COD and moves to its post-flip allocation in operating year ${m.flip_year} under the modeled waterfall.`,68,350,1115);
paired(structure,`${p(m.structure.sponsor_irr)} sponsor XIRR after tax`,
  'The staged case includes the timing of construction equity, partner cash allocations and investor tax effects.',68,478,1115);
notes(structure,'Terms are analyst assumptions. The real Gemini sponsor announced credit facilities and tax equity but the case structure, ITC, tax recovery and three-party economics are modeled.',['GEM','GEMFIN']);

const actions=page('OPEN DILIGENCE','Evidence required for reconsideration','Each workstream has a measurable trigger');
paired(actions,'Public equity','Track realized upstream margin and cash reinvestment against the FY2027–31 segment and benchmark price assumptions.',68,224,1100);
paired(actions,'Strategic M&A','Reconcile realized synergies and sustaining capex against the modeled path to positive EPS accretion.',68,352,1100);
paired(actions,'Project finance','Verify contract terms and tax-credit proceeds. Resize debt around downside coverage and fund the augmentation plan.',68,480,1100);
notes(actions,'The case files include formula audit tabs and full primary-source links. The sponsor hurdle, covenant and credit terms are hypothetical.',['XOMQ','DEAL','GEM']);

const pptx=await PresentationFile.exportPptx(deck);
await pptx.save(output);
if (preview) {
  await fs.mkdir(preview, {recursive:true});
  for (const [i,slide] of deck.slides.items.entries()) {
    const png = await deck.export({slide,format:'png',scale:1});
    await fs.writeFile(path.join(preview,`slide-${i+1}.png`),new Uint8Array(await png.arrayBuffer()));
  }
}
