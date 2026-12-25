// Bank operating-model diagram — single slide, all native shapes.
// Geometry measured from source image (1376x752 px) mapped onto 13.333x7.5 in.
const pptxgen = require("pptxgenjs");

const P = new pptxgen();
P.layout = "LAYOUT_WIDE";
P.author = "ZCode";
P.title = "Bank Operating Model";

const SX = 13.25 / 1376, SY = 7.42 / 752;
const X = p => +(p * SX).toFixed(3), Y = p => +(p * SY).toFixed(3);
const W = p => +(p * SX).toFixed(3), H = p => +(p * SY).toFixed(3);

const GREEN = "177B57", LGREEN = "8EC6A1", GRAY = "B2B2B2", SGRAY = "C5C5C5";
const BORD = "808080", DARK = "000000", WHITE = "FFFFFF";
const FONT = "Arial";

const s = P.addSlide();
s.background = { color: WHITE };

// homePlate pentagon with centered text
function arrow(x, y, w, h, text, fill, color, fontSize) {
  s.addText(text, {
    shape: P.shapes.PENTAGON, x: X(x), y: Y(y), w: W(w), h: H(h),
    fill: { color: fill }, line: { color: fill === GREEN ? GREEN : "404040", width: 0.75 },
    fontFace: FONT, fontSize, bold: true, color, align: "center", valign: "middle", margin: 0,
  });
}
// plain rect with centered text
function box(x, y, w, h, text, o = {}) {
  s.addText(text, {
    x: X(x), y: Y(y), w: W(w), h: H(h),
    fill: { color: o.fill || GRAY },
    line: o.noLine ? { type: "none" } : { color: o.lineColor || BORD, width: o.lineW || 0.75 },
    fontFace: FONT, fontSize: o.fontSize || 9, bold: o.bold !== false,
    color: o.color || DARK, align: "center", valign: "middle", margin: 0,
    vert: o.vert || "horz",
  });
}

// ---------- top group headers (y 4-58) ----------
arrow(240, 4, 299, 54, "Sales", GREEN, WHITE, 13);
arrow(544, 4, 549, 54, "Operations", GREEN, WHITE, 13);
box(1105, 4, 155, 128, "Sales &\nproduct\nmgmt.", { fill: GREEN, color: WHITE, fontSize: 12, noLine: true });
box(1286, 4, 85, 128, "Sup-\nport\nfunc-\ntions", { fill: GREEN, color: WHITE, fontSize: 10, noLine: true });

// ---------- sub-headers (y 64-132) ----------
const sub = { fill: GREEN, color: WHITE, noLine: true };
box(240, 64, 125, 68, "Branch", { ...sub, fontSize: 10 });
box(368, 64, 74, 68, "Non-branch based", { ...sub, fontSize: 10 });
box(448, 64, 83, 68, "Direct banking", { ...sub, fontSize: 10 });
box(544, 64, 127, 68, "Acct. open, origination, fulfillment & renewal", { ...sub, fontSize: 9 });
box(672, 64, 128, 68, "Decisioning & risk mgmt.", { ...sub, fontSize: 9.5 });
box(801, 64, 128, 68, "Processing", { ...sub, fontSize: 10 });
box(930, 64, 128, 68, "Post-sale admin, custody, collection", { ...sub, fontSize: 9 });
box(1059, 64, 34, 68, "", { ...sub });

// ---------- vertical channel strips (y 134-748) ----------
const strip = { vert: "vert", fontSize: 9, bold: false };
box(242, 134, 38, 614, "Customer-facing advisors (i.e., platform and product specialists)", strip);
box(282, 134, 38, 614, "Customer-facing service personnel (i.e., account services, transaction services)", strip);
box(322, 134, 38, 614, "Non-customer facing", strip);
box(368, 134, 74, 614, "Hunter sales, agents, 3rd party sales, mobile sales force", strip);
box(450, 134, 38, 614, "Online banking incl. portal content mgmt.", strip);
box(490, 134, 39, 614, "Telephony (i.e., call centers, call center mgmt.)", strip);
box(1059, 134, 34, 614, "Operations management", strip);
box(1105, 134, 72, 614, "Sales & channel management; sales support", strip);

// product mgmt. blocks (banking / credit / investment)
box(1186, 134, 76, 156, "Product mgmt. & product support", { vert: "vert", fontSize: 9.5, bold: false });
box(1186, 310, 76, 261, "Product mgmt. & product support", { vert: "vert", fontSize: 9.5, bold: false });
box(1186, 595, 76, 153, "Product mgmt. & product support", { vert: "vert", fontSize: 9.5, bold: false });

// ---------- support functions column ----------
box(1286, 134, 85, 614, "", { fill: SGRAY, noLine: true });
s.addText("NOT IN SCOPE", {
  x: X(1286), y: Y(320), w: W(85), h: H(60), fontFace: FONT, fontSize: 11,
  bold: true, color: "595959", align: "center", valign: "middle", margin: 0,
});
s.addText("IT,\nFinance,\nRisk\nport-\nfolio\nmgmt.,\nHR", {
  x: X(1286), y: Y(430), w: W(85), h: H(150), fontFace: FONT, fontSize: 10,
  bold: true, color: "808080", align: "center", valign: "top", margin: 0,
});

// ---------- processing sub-labels (y 134-236) ----------
const pl = { vert: "vert", fontSize: 5.5, bold: false, lineW: 0.5 };
box(804, 134, 28, 102, "Domestic paym manually", pl);
box(834, 134, 30, 102, "Domestic paym electronically", pl);
box(866, 134, 30, 102, "Internat. paym manually", pl);
box(898, 134, 30, 102, "Internat. paym electronically", pl);

// ---------- left product groups ----------
arrow(0, 134, 70, 156, "Ban-\nking", GREEN, WHITE, 11);
arrow(0, 310, 70, 261, "Credit", GREEN, WHITE, 11);
arrow(0, 595, 70, 153, "In-vest-\nment", GREEN, WHITE, 11);

const prods = [
  [134, 182, "Current/transaction accounts"], [187, 236, "Savings"], [241, 290, "Other"],
  [309, 358, "Real estate secured loans"], [362, 411, "Consumer secured loans"],
  [415, 464, "Consumer unsecured loans"], [469, 518, "Credit cards"], [523, 571, "Other credit"],
  [595, 642, "Bank securities"], [647, 695, "3rd party mutual funds"], [699, 748, "Other investment"],
];
prods.forEach(([y0, y1, t]) => arrow(74, y0, 166, y1 - y0, t, LGREEN, DARK, 9));

// ---------- KPI cells ----------
const kpi = (x, y0, y1, w, t, fontSize = 9) => box(x, y0, w, y1 - y0, t, { fontSize });
const rows = [
  [134, 182], [187, 236], [241, 290],
  [309, 358], [362, 411], [415, 464], [469, 518], [523, 571],
  [595, 642], [647, 695], [699, 748],
];
const origA = "# of accounts opened", origAR = "# of accounts opened / renewed";
const loan = "# loans originated/renewed/extended", loanOut = "# of loans, contracts outstanding";
const acct = "# of accounts";
const cells = [
  [origA, null, "# of active accounts"],
  [origAR, null, acct],
  [origAR, null, acct],
  [loan, null, loanOut],
  [loan, null, loanOut],
  [loan, null, loanOut],
  ["# of cards activated / # of active cards", "# of credit card transactions", "# of active cards"],
  [loan, null, loanOut],
  [origA, "SPLIT", acct],
  [origA, "SPLIT", acct],
  [origA, "Domestic & internat. proc.", acct],
];
cells.forEach(([a, p, post], i) => {
  const [y0, y1] = rows[i];
  const wide = i >= 3 && i <= 7;               // credit rows span into Decisioning col
  kpi(544, y0, y1, wide ? 254 : 182, a);
  if (p === "SPLIT") {
    kpi(802, y0, y1, 62, "Domestic secu. proc.");
    kpi(864, y0, y1, 62, "Internat. secu. proc.");
  } else if (p) {
    kpi(802, y0, y1, 124, p);
  }
  kpi(930, y0, y1, 126, post);
});

P.writeFile({ fileName: "Bank-Operating-Model.pptx" }).then(() => console.log("written"));
