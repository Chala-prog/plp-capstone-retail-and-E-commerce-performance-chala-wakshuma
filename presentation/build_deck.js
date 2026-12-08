const pptxgen = require("pptxgenjs");
const { applyTheme } = require("/mnt/skills/public/pptx/scripts/apply_theme.js");
const D = require("./deck_data.json");

const THEME = { name: "Retail Capstone", headFontFace: "Arial", bodyFontFace: "Arial",
  colors: { dk1: "1B2430", lt1: "FFFFFF", dk2: "1F3A5F", lt2: "F4F6F8", accent1: "1F3A5F", accent2: "2A9D8F", accent3: "E76F51",
            accent4: "9AA5B1", accent5: "E9C46A", accent6: "8AB17D", hlink: "2A9D8F", folHlink: "9AA5B1" } };
const NAVY = "1F3A5F", TEAL = "2A9D8F", ORANGE = "E76F51", GREY = "9AA5B1", LIGHT = "F4F6F8", INK = "1B2430";

const pres = new pptxgen(); pres.layout = "LAYOUT_16x9"; pres.theme = { headFontFace: "Arial", bodyFontFace: "Arial" };
pres.title = "Retail & E-commerce Performance - Capstone"; pres.author = "Chala Wakshuma";
const C = pres.SchemeColor;

pres.defineSlideMaster({ title: "TITLE_DARK", background: { color: NAVY },
  objects: [] });
pres.defineSlideMaster({ title: "CONTENT", background: { color: "FFFFFF" },
  objects: [ { rect: { x: 0, y: 0, w: 10, h: 0.12, fill: { color: NAVY } } },
             { text: { text: "Retail & E-commerce Performance  |  Chala Wakshuma", options: { x: 0.5, y: 5.3, w: 6, h: 0.25, fontSize: 8, color: GREY, isTextBox: true, margin: 0 } } } ],
  slideNumber: { x: 9.1, y: 5.3, w: 0.5, h: 0.25, fontSize: 8, color: GREY },
  });

const T = (s, text) => s.addText(text, { x: 0.5, y: 0.3, w: 9, h: 0.75, fontSize: 21, bold: true, color: NAVY, margin: 0, valign: "top", isTextBox: true, objectName: "Title" });
const card = (s, x, y, w, h, big, small, col = NAVY, name) => {
  s.addShape(pres.shapes.RECTANGLE, { x, y, w, h, fill: { color: LIGHT }, line: { color: "D0D5DB", width: 0.75 }, objectName: name || "card" });
  s.addText(big, { x: x + 0.15, y: y + 0.08, w: w - 0.3, h: h * 0.5, fontSize: 24, bold: true, color: col, margin: 0, valign: "middle", isTextBox: true });
  s.addText(small, { x: x + 0.15, y: y + h * 0.55, w: w - 0.3, h: h * 0.42, fontSize: 10.5, color: INK, margin: 0, valign: "top", isTextBox: true });
};
const axisStyle = { catAxisLabelColor: "555555", valAxisLabelColor: "555555", catAxisLabelFontSize: 9, valAxisLabelFontSize: 9,
  valGridLine: { color: "E3E7EB", size: 0.5 }, catGridLine: { style: "none" }, catAxisLabelFontFace: "Arial", valAxisLabelFontFace: "Arial" };

// 1 Title ---------------------------------------------------------------
pres.addSection({ title: "Open" });
let s = pres.addSlide({ masterName: "TITLE_DARK", sectionTitle: "Open" });
s.addText("Who drives growth, who is slipping away, and where should the next promotion aim?", { x: 0.7, y: 1.2, w: 8.6, h: 1.6, fontSize: 30, bold: true, color: "FFFFFF", margin: 0, isTextBox: true, valign: "top" });
s.addText("Retail & E-commerce Performance  |  RFM segmentation and time-series analysis of 1.07m invoice lines", { x: 0.7, y: 3.1, w: 8.6, h: 0.5, fontSize: 14, color: "C9D6E8", margin: 0, isTextBox: true });
s.addText("Chala Wakshuma  |  Junior Data Analyst  |  Data: UCI Online Retail II (CC BY 4.0)", { x: 0.7, y: 4.6, w: 8.6, h: 0.4, fontSize: 11, color: "9FB3CC", margin: 0, isTextBox: true });
s.addNotes("0:00-0:30. Introduce myself and the question the Commercial Director asked. One sentence answer teaser: revenue is flat, the core is concentrated, and 342 valuable customers are slipping.");

// 2 Decision --------------------------------------------------------------
pres.addSection({ title: "Story" });
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Story" });
T(s, "The decision: protect the core or buy new growth? The data say protect first.");
card(s, 0.5, 1.4, 2.9, 1.9, "Flat", "Net revenue +1.5% year on year (p = 0.65): not distinguishable from zero growth", NAVY, "c1");
card(s, 3.55, 1.4, 2.9, 1.9, "70%", "of spend comes from 25% of customers (Champions)", TEAL, "c2");
card(s, 6.6, 1.4, 2.9, 1.9, "342", "high-value customers lapsing: £941k spend in year 1, £184k in year 2", ORANGE, "c3");
s.addText([{ text: "Business question  ", options: { bold: true, color: NAVY } },
  { text: "Which products and regions drive growth, which customers are most valuable and at risk, and where should the next promotion be targeted?", options: { color: INK } }],
  { x: 0.5, y: 3.65, w: 9, h: 0.9, fontSize: 13, margin: 0, isTextBox: true, valign: "top" });
s.addNotes("0:30-1:15. Frame the decision: the Director owns the promo calendar and budget. Three numbers carry the story. Everything after this slide is the evidence.");

// 3 Data trust ------------------------------------------------------------
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Story" });
T(s, "Every one of 1,067,371 raw rows is accounted for before any analysis");
const rows = [["34,335", "exact duplicates removed"], ["5,799", "postage / fee / manual lines separated from merchandise"], ["2,662", "order + cancellation reversals netted (e.g. 80,995 units cancelled in 12 min)"], ["5,965", "invalid price / quantity lines rejected"]];
rows.forEach((r, i) => {
  s.addText(r[0], { x: 0.5, y: 1.35 + i * 0.72, w: 1.5, h: 0.6, fontSize: 24, bold: true, color: i === 2 ? ORANGE : NAVY, margin: 0, isTextBox: true, valign: "middle", align: "right" });
  s.addText(r[1], { x: 2.2, y: 1.35 + i * 0.72, w: 4.0, h: 0.6, fontSize: 12, color: INK, margin: 0, isTextBox: true, valign: "middle" });
});
s.addShape(pres.shapes.RECTANGLE, { x: 6.6, y: 1.35, w: 2.9, h: 2.85, fill: { color: LIGHT }, line: { color: "D0D5DB", width: 0.75 }, objectName: "privacy" });
s.addText([{ text: "Privacy by design", options: { bold: true, color: NAVY, breakLine: true } },
  { text: "Customer ID replaced by salted HMAC pseudonym; raw ID dropped in cleaning", options: { bullet: true, breakLine: true } },
  { text: "Published files hold aggregates only", options: { bullet: true, breakLine: true } },
  { text: "Countries with <10 customers pooled", options: { bullet: true } }],
  { x: 6.75, y: 1.45, w: 2.6, h: 2.65, fontSize: 11, color: INK, margin: 0, isTextBox: true, valign: "top", paraSpaceAfter: 6 });
s.addText("Audited on six quality dimensions; cleaning function returns a log; clean tables loaded to SQLite; 4 unit tests assert row reconciliation.", { x: 0.5, y: 4.4, w: 9, h: 0.5, fontSize: 11, italic: true, color: "555555", margin: 0, isTextBox: true });
s.addNotes("1:15-2:15. Trust before insight. Highlight the reversal rule: a naive analysis would have reported an 80,995-unit sale and a 95%-return product. Customer ID is pseudonymised before anything is stored.");

// 4 Growth -----------------------------------------------------------------
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Story" });
T(s, "Revenue is flat; autumn carries the year (Sep-Nov is ~37% of sales)");
s.addChart(pres.charts.LINE, [{ name: "Net revenue (£k)", labels: D.months, values: D.net }],
  Object.assign({ x: 0.4, y: 1.2, w: 6.3, h: 3.9, chartColors: [NAVY], lineSize: 2.5, lineDataSymbol: "circle", lineDataSymbolSize: 5, showLegend: false,
    showTitle: true, title: "Net revenue by month (£k), Dec 2009 - Nov 2011", titleFontSize: 11, titleColor: INK, titleFontFace: "Arial", valAxisLabelFormatCode: "#,##0", catAxisLabelRotate: 315 }, axisStyle));
card(s, 6.95, 1.3, 2.6, 1.15, "+1.5%", "year-on-year net revenue (£9.16m to £9.29m)", NAVY, "k1");
card(s, 6.95, 2.55, 2.6, 1.15, "p = 0.65", "paired t-test; 95% CI -£43k to +£66k per month", ORANGE, "k2");
card(s, 6.95, 3.8, 2.6, 1.15, "-4% / +5.7%", "orders / average order value", TEAL, "k3");
s.addNotes("2:15-3:30. Time-series view (Section 4.8). Two complete trading years Dec-Nov; Dec 2011 is partial so excluded. The growth is within noise: n=12 monthly pairs, low power, so it rules out big growth not small. Strong seasonality => timing matters for the promotion.");

// 5 Products & regions --------------------------------------------------------
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Story" });
T(s, "Growth sits in three ranges and a few export markets; candles fell 25%");
s.addChart(pres.charts.BAR, [{ name: "Change in net revenue, Y2 vs Y1 (£k)", labels: D.fam.l, values: D.fam.v }],
  Object.assign({ x: 0.4, y: 1.2, w: 5.2, h: 3.9, barDir: "bar", chartColors: [TEAL], invertedColors: [ORANGE], showLegend: false, showTitle: true,
    title: "By product family (£k change)", titleFontSize: 11, titleColor: INK, titleFontFace: "Arial", showValue: true, dataLabelFontSize: 8, dataLabelFormatCode: "#,##0", dataLabelColor: INK, valAxisLabelFormatCode: "#,##0", catAxisLabelPos: "low" }, axisStyle));
s.addChart(pres.charts.BAR, [{ name: "Change in net revenue, Y2 vs Y1 (£k)", labels: D.ctry.l, values: D.ctry.v }],
  Object.assign({ x: 5.7, y: 1.2, w: 3.9, h: 2.9, barDir: "bar", chartColors: [TEAL], showLegend: false, showTitle: true,
    title: "Top non-UK countries (£k change)", titleFontSize: 11, titleColor: INK, titleFontFace: "Arial", showValue: true, dataLabelFontSize: 8, dataLabelFormatCode: "#,##0", dataLabelColor: INK }, axisStyle));
s.addText("UK = 84% of revenue, flat (-0.5%). Australia, Japan, Norway have only 10-15 customers: opportunistic.", { x: 5.8, y: 4.2, w: 3.7, h: 0.8, fontSize: 10.5, color: INK, margin: 0, isTextBox: true, valign: "top" });
s.addNotes("3:30-4:30. Kitchen & dining +267k, Storage +127k, Seasonal +61k. Candles & fragrance -172k (-25%): investigate before promoting. Countries: France, Spain, Belgium have 29-93 customers so are credible pilots; the percentage growth on 10-15 customer markets is volatile.");

// 6 Customers -------------------------------------------------------------------
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Story" });
T(s, "RFM shows a concentrated core and a slipping, high-value group down £757k year on year");
s.addChart(pres.charts.BAR, [{ name: "% of customers", labels: D.seg.l, values: D.seg.c }, { name: "% of spend", labels: D.seg.l, values: D.seg.s }],
  Object.assign({ x: 0.4, y: 1.2, w: 6.4, h: 3.9, barDir: "col", barGrouping: "clustered", chartColors: [GREY, NAVY], showLegend: true, legendPos: "t", legendFontSize: 9,
    showTitle: true, title: "RFM segments: share of customers vs share of spend (%)", titleFontSize: 11, titleColor: INK, titleFontFace: "Arial", catAxisLabelRotate: 315 }, axisStyle));
card(s, 7.0, 1.3, 2.55, 1.15, "1,469", "Champions: 25% of customers, 70% of spend", NAVY, "s1");
card(s, 7.0, 2.55, 2.55, 1.15, "342", "At Risk / Can't Lose Them with high spend", ORANGE, "s2");
card(s, 7.0, 3.8, 2.55, 1.15, "£941k > £184k", "their spend, year 1 to year 2", ORANGE, "s3");
s.addNotes("4:30-5:45. RFM (Section 5.8): recency, frequency (distinct invoices), monetary (net of returns), scored 1-5 by quintile and mapped to 10 named segments. The decision-relevant group is At Risk + Can't Lose Them with Monetary score >= 4: the published breakdown includes 247 UK At Risk, 68 UK Can't Lose Them averaging £6.7k each, and 26 international At Risk. Region is not a useful targeting variable (chi-square Cramer's V = 0.03).");

// 7 Recommendations ----------------------------------------------------------------
pres.addSection({ title: "Act" });
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Act" });
T(s, "Recommendation: a targeted win-back before the autumn peak, not a blanket discount");
const recs = [["1  Win back", "Late Aug / early Sep: personal outreach to 68 UK 'Can't Lose Them'; offer email to the 'At Risk' segment. 20% hold-out group.", ORANGE],
  ["2  Protect", "Champions get early access to autumn ranges, no price cuts. They already buy often (median 10 orders).", NAVY],
  ["3  Weight the mix", "Lead with Kitchen & dining, Storage, Seasonal. Pilot France, Spain, Belgium. Review Candles & fragrance first.", TEAL],
  ["4  Fix leaks", "Account-creation incentive at checkout: guest revenue share rose 11.4% to 14.9% and cannot be targeted.", GREY]];
recs.forEach((r, i) => {
  const x = 0.5 + (i % 2) * 4.55, y = 1.3 + Math.floor(i / 2) * 1.75;
  s.addShape(pres.shapes.RECTANGLE, { x, y, w: 4.4, h: 1.6, fill: { color: LIGHT }, line: { color: "D0D5DB", width: 0.75 }, objectName: "rec" + i });
  s.addShape(pres.shapes.RECTANGLE, { x, y, w: 0.09, h: 1.6, fill: { color: r[2] }, line: { color: r[2], width: 0 }, objectName: "recbar" + i });
  s.addText(r[0], { x: x + 0.25, y: y + 0.1, w: 4, h: 0.35, fontSize: 14, bold: true, color: NAVY, margin: 0, isTextBox: true });
  s.addText(r[1], { x: x + 0.25, y: y + 0.5, w: 4, h: 1.0, fontSize: 12.5, color: INK, margin: 0, isTextBox: true, valign: "top" });
});
s.addNotes("5:45-6:45. Answer to 'where should the next promotion be targeted': lapsing high-value customers, launched before Sep-Nov, weighted to growing ranges; test, don't assume (hold-out).");

// 8 Impact & limitations ----------------------------------------------------------------
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Act" });
T(s, "Impact is modest but measurable: £34k to £127k net gain, base case £63k");
const hdr = (t) => ({ text: t, options: { fontSize: 9.5, bold: true, color: "FFFFFF", fill: { color: NAVY }, align: "center" } });
s.addTable([[hdr("Scenario"), hdr("Reactivated"), hdr("Spend recovered"), hdr("Net gain after 10% discount"), hdr("% of net revenue")],
  ["Low", "10%", "40%", "£34k", "0.4%"], ["Base", "15%", "50%", "£63k", "0.7%"], ["High", "25%", "60%", "£127k", "1.4%"]],
  { x: 0.5, y: 1.3, w: 5.4, colW: [0.8, 1.1, 1.1, 1.5, 0.9], fontSize: 10, color: INK, align: "center", border: { type: "solid", pt: 0.5, color: "D0D5DB" }, rowH: 0.38 });
s.addText("Assumptions, not forecasts (editable in the Excel workbook). Success test: >=15% of the 342 reactivated within 90 days vs hold-out.", { x: 0.5, y: 3.0, w: 5.4, h: 0.7, fontSize: 10.5, italic: true, color: "555555", margin: 0, isTextBox: true, valign: "top" });
s.addText([{ text: "Limitations", options: { bold: true, color: NAVY, breakLine: true } },
  { text: "2009-2011 single retailer: method, not today's sizing", options: { bullet: true, breakLine: true } },
  { text: "23% of lines have no customer ID", options: { bullet: true, breakLine: true } },
  { text: "Product families inferred from keywords", options: { bullet: true, breakLine: true } },
  { text: "12 monthly pairs: low power; RFM is descriptive", options: { bullet: true, breakLine: true } },
  { text: "Observational: only a hold-out proves uplift", options: { bullet: true } }],
  { x: 6.3, y: 1.3, w: 3.2, h: 3.4, fontSize: 11, color: INK, margin: 0, isTextBox: true, valign: "top", paraSpaceAfter: 5 });
s.addNotes("6:45-7:00 (+ buffer). Be upfront: the group's net spend fell by £757k year on year; the campaign gain is a fraction of that. Margin is not in the data.");

// 9 Live code ----------------------------------------------------------------------------
pres.addSection({ title: "Code" });
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Code" });
T(s, "Live code walk-through (3 minutes)");
s.addText("notebooks/retail_analysis_walkthrough.ipynb", { x: 0.5, y: 0.85, w: 9, h: 0.3, fontSize: 11, color: "555555", margin: 0, isTextBox: true });
const steps = [["0:00", "Process", "audit_quality() + clean_retail() return tables AND a cleaning log"], ["0:50", "SQL", "Window function (LAG, moving avg) and GROUP BY ... HAVING + JOIN on SQLite"],
  ["1:50", "Segment", "RFM table: who is At Risk with Monetary >= 4"], ["2:30", "Statistics", "Paired t-test result and why the CI includes zero"]];
steps.forEach((r, i) => {
  s.addText(r[0], { x: 0.5, y: 1.35 + i * 0.85, w: 0.8, h: 0.6, fontSize: 14, bold: true, color: TEAL, margin: 0, isTextBox: true, valign: "middle" });
  s.addText([{ text: r[1] + "  ", options: { bold: true, color: NAVY } }, { text: r[2], options: { color: INK } }], { x: 1.4, y: 1.35 + i * 0.85, w: 8, h: 0.6, fontSize: 13, margin: 0, isTextBox: true, valign: "middle" });
});
s.addText("Reproducible: git clone, pip install -r requirements.txt, python run_all.py", { x: 0.5, y: 4.9, w: 9, h: 0.3, fontSize: 11, italic: true, color: "555555", margin: 0, isTextBox: true });
s.addNotes("7:00-10:00. Switch to Jupyter (kernel already running; outputs pre-executed as a fallback). Keep to the four beats above.");

// 10 Q&A ----------------------------------------------------------------------------------
pres.addSection({ title: "Q&A" });
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Q&A" });
T(s, "Panel Q&A (5 minutes): questions I expect");
s.addText([
  { text: "Why not delete outliers like the reference notebooks? Top customers ARE the outliers; flagged, not deleted.", options: { bullet: true, breakLine: true } },
  { text: "Is the 1.5% growth significant? No: p = 0.65; CI spans zero; n = 12 so low power.", options: { bullet: true, breakLine: true } },
  { text: "Why distinct invoices for Frequency? A basket with 40 lines is one visit, not 40.", options: { bullet: true, breakLine: true } },
  { text: "How is privacy protected? Salted HMAC pseudonyms, aggregates only, small-cell suppression.", options: { bullet: true, breakLine: true } },
  { text: "How good is the scenario? Assumption-driven; hold-out test is the real measurement.", options: { bullet: true, breakLine: true } },
  { text: "Why would data from 2011 matter? Method and structure transfer; numbers do not.", options: { bullet: true } }],
  { x: 0.5, y: 1.3, w: 9, h: 3.6, fontSize: 13, color: INK, margin: 0, isTextBox: true, valign: "top", paraSpaceAfter: 9 });
s.addNotes("Backup: statistical tests T2 (intl vs UK orders: median £422 vs £299, Cliff's delta 0.27) and T3 (lapse by region: V = 0.03) are in docs/04_analysis_notes.md.");

(async () => { await pres.writeFile({ fileName: "retail_capstone_presentation.pptx" }); await applyTheme("retail_capstone_presentation.pptx", THEME); console.log("ok"); })();
