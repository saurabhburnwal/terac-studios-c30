// Terac Drop 01 "CLAIMED" — A05 WILDCARD (card A05, wildcard swag; output files keep the A04W_ prefix): GROUND TRUTH edition (black tote + black cap)
// Built from the S04 GROUND TRUTH sticker: black ground, cream type, Terac Blue on "TRUTH".
// Tote: black cotton canvas, screen print, 2 spot inks (Cream + Terac Blue). Black areas = no ink (canvas shows).
// Cap: black 6-panel, front = laser-cut woven patch of the S04 seal, back = cream embroidery.
import { readFileSync, writeFileSync } from "node:fs";
import { execFileSync } from "node:child_process";

const OUT = new URL("./out/", import.meta.url).pathname;
const embedJpg = (file, width = 1000) => {
  const b64 = execFileSync("ffmpeg", ["-loglevel", "error", "-i", OUT + file, "-vf", `scale=${width}:-1`, "-f", "image2pipe", "-vcodec", "mjpeg", "-q:v", "4", "-"]).toString("base64");
  return `data:image/jpeg;base64,${b64}`;
};
const BLUE = "#0A06F7", INK = "#111111", CREAM = "#F7F6F2", BG = "#E7E6E1";
const BLACK = "#161616"; // dyed black canvas / cap twill (garment colour, not an ink)
const FONT = "Geist, Inter, Helvetica, Arial, sans-serif";
const MARK_D = readFileSync(new URL("./brand/logo.svg", import.meta.url), "utf8").match(/ d="([^"]+)"/)[1];
const mark = (cx, cy, h, fill) => {
  const s = h / 146;
  return `<path fill-rule="evenodd" fill="${fill}" transform="translate(${(cx - 69.5 * s).toFixed(2)} ${(cy - 73 * s).toFixed(2)}) scale(${s.toFixed(4)})" d="${MARK_D}"/>`;
};
const esc = (t) => t.replace(/&/g, "&amp;").replace(/</g, "&lt;");
const txt = (x, y, s, { size, fill, weight = 600, anchor = "middle", ls = 0 }) =>
  `<text x="${x}" y="${y}" text-anchor="${anchor}" font-family="${FONT}" font-weight="${weight}" font-size="${size}" letter-spacing="${ls}" fill="${fill}">${esc(s)}</text>`;
const svg = (w, h, body, title) =>
  `<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}"><title>${title}</title>${body}</svg>\n`;

// Same scallop as the S04 sticker (gen-stickers.mjs)
const poly = (pts) => "M" + pts.map((p) => p.map((v) => v.toFixed(2)).join(" ")).join("L") + "Z";
const scallop = (cx, cy, R, n, depth) =>
  poly(Array.from({ length: 360 }, (_, i) => {
    const t = (i / 360) * Math.PI * 2;
    const r = R * (1 - depth * (0.5 - 0.5 * Math.cos(n * t)));
    return [cx + r * Math.cos(t), cy + r * Math.sin(t)];
  }));

// GROUND TRUTH seal drawn on a 600 x 600 grid, same layout as S04.
// fill: seal ground (null = none, the black garment shows). edge: scallop outline colour (null = no outline).
const seal = ({ fill = null, edge = null, edgeW = 6, small = true }) => `
  ${fill ? `<path d="${scallop(300, 300, 274, 24, 0.075)}" fill="${fill}"/>` : ""}
  ${edge ? `<path d="${scallop(300, 300, 274, 24, 0.075)}" fill="none" stroke="${edge}" stroke-width="${edgeW}" stroke-linejoin="round"/>` : ""}
  <circle cx="300" cy="300" r="200" fill="none" stroke="${CREAM}" stroke-width="3" stroke-dasharray="2 10" stroke-linecap="round"/>
  ${small ? txt(300, 210, "CERTIFIED", { size: 26, fill: CREAM, weight: 600, ls: 6 }) : ""}
  ${txt(300, 300, "GROUND", { size: 70, fill: CREAM, weight: 800, ls: 2 })}
  ${txt(300, 372, "TRUTH", { size: 70, fill: BLUE, weight: 800, ls: 2 })}
  ${small ? txt(300, 428, "HUMAN-LABELLED", { size: 22, fill: CREAM, weight: 600, ls: 5 }) : ""}`;
const place = (body, cx, cy, size, rot = 0) =>
  `<g transform="translate(${cx - size / 2} ${cy - size / 2}) rotate(${rot} ${size / 2} ${size / 2}) scale(${(size / 600).toFixed(4)})">${body}</g>`;

const dim = (x1, y1, x2, y2, label, vertical = false) => {
  const mx = (x1 + x2) / 2, my = (y1 + y2) / 2;
  return `<g stroke="${INK}" stroke-width="1.2" opacity="0.6"><line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}"/>
  ${vertical ? `<line x1="${x1 - 6}" y1="${y1}" x2="${x1 + 6}" y2="${y1}"/><line x1="${x2 - 6}" y1="${y2}" x2="${x2 + 6}" y2="${y2}"/>`
             : `<line x1="${x1}" y1="${y1 - 6}" x2="${x1}" y2="${y1 + 6}"/><line x1="${x2}" y1="${y2 - 6}" x2="${x2}" y2="${y2 + 6}"/>`}</g>
  ${vertical ? `<text transform="translate(${mx - 10} ${my}) rotate(-90)" text-anchor="middle" font-family="${FONT}" font-size="14" fill="${INK}" opacity="0.7">${label}</text>`
             : txt(mx, my - 10, label, { size: 14, fill: INK, weight: 500 })}`;
};

// ---------- TOTE (380 x 420 mm at 1.4 px/mm -> 532 x 588) ----------
const TW = 532, TH = 588, gx = 46;
const toteBody = (x, y, inner) => `
  <g transform="translate(${x} ${y})">
    <path d="M120 0 C120 -190, ${TW - 120} -190, ${TW - 120} 0" fill="none" stroke="${BLACK}" stroke-width="34" stroke-linecap="butt"/>
    <rect x="0" y="0" width="${TW}" height="${TH}" rx="6" fill="${BLACK}"/>
    <line x1="0" y1="22" x2="${TW}" y2="22" stroke="${CREAM}" stroke-opacity="0.18" stroke-dasharray="4 5"/>
    ${inner}
  </g>`;

// Front: the seal, big. 300 mm across (420 px), scallop edge printed in cream.
const toteFrontArt = `
  ${txt(gx, 70, "DROP 01 · WILDCARD", { size: 14, fill: CREAM, weight: 700, anchor: "start", ls: 3 })}
  ${txt(TW - gx, 70, "No. TR-0001", { size: 14, fill: CREAM, weight: 700, anchor: "end", ls: 3 })}
  ${place(seal({ edge: CREAM, edgeW: 5 }), TW / 2, 300, 420, -6)}
  ${txt(TW / 2, TH - 52, "Every label has a person behind it.", { size: 18, fill: CREAM, weight: 600 })}`;

// Back: one line, the sticker's colour logic in type.
const toteBackArt = `
  ${txt(gx, 190, "Ground", { size: 76, fill: CREAM, weight: 800, anchor: "start", ls: -2 })}
  ${txt(gx, 270, "truth", { size: 76, fill: BLUE, weight: 800, anchor: "start", ls: -2 })}
  ${txt(gx, 350, "is a person.", { size: 76, fill: CREAM, weight: 800, anchor: "start", ls: -2 })}
  ${txt(gx, 410, "Everyone is an expert in something.", { size: 20, fill: CREAM, weight: 500, anchor: "start" })}
  ${mark(gx + 30, TH - 90, 60, CREAM)}
  ${txt(gx + 72, TH - 82, "terac.com", { size: 20, fill: CREAM, weight: 600, anchor: "start" })}
  ${txt(TW - gx, TH - 82, "HUMAN-LABELLED", { size: 14, fill: CREAM, weight: 700, anchor: "end", ls: 3 })}`;

writeFileSync(OUT + "A04W_tote_front_print.svg", svg(TW, TH, `<rect width="${TW}" height="${TH}" fill="${BLACK}"/>${toteFrontArt}`, "A05 Wildcard — GROUND TRUTH tote, front print (Cream + Terac Blue on black)"));
writeFileSync(OUT + "A04W_tote_back_print.svg", svg(TW, TH, `<rect width="${TW}" height="${TH}" fill="${BLACK}"/>${toteBackArt}`, "A05 Wildcard — GROUND TRUTH tote, back print (Cream + Terac Blue on black)"));

// ---------- CAP (black 6-panel, ~200 mm wide at 2.1 px/mm) ----------
const S = `stroke="${CREAM}" stroke-opacity="0.22" stroke-width="2"`;
const capFront = (cx, base, inner) => `
  <g>
    <path d="M${cx - 230} ${base} C${cx - 236} ${base - 250}, ${cx + 236} ${base - 250}, ${cx + 230} ${base} Z" fill="${BLACK}"/>
    <path d="M${cx} ${base - 186} C${cx - 70} ${base - 150}, ${cx - 104} ${base - 70}, ${cx - 110} ${base}" fill="none" ${S}/>
    <path d="M${cx} ${base - 186} C${cx + 70} ${base - 150}, ${cx + 104} ${base - 70}, ${cx + 110} ${base}" fill="none" ${S}/>
    <circle cx="${cx}" cy="${base - 188}" r="9" fill="${BLACK}" ${S}/>
    <path d="M${cx - 250} ${base - 2} C${cx - 200} ${base + 92}, ${cx + 200} ${base + 92}, ${cx + 250} ${base - 2} C${cx + 160} ${base + 22}, ${cx - 160} ${base + 22}, ${cx - 250} ${base - 2} Z" fill="#0E0E0E" ${S}/>
    ${inner}
  </g>`;
const capBack = (cx, base, inner) => `
  <g>
    <path d="M${cx - 230} ${base} C${cx - 236} ${base - 250}, ${cx + 236} ${base - 250}, ${cx + 230} ${base} Z" fill="${BLACK}"/>
    <path d="M${cx} ${base - 186} L${cx} ${base - 150}" ${S}/>
    <path d="M${cx - 80} ${base} C${cx - 80} ${base - 80}, ${cx + 80} ${base - 80}, ${cx + 80} ${base} Z" fill="${BG}"/>
    <rect x="${cx - 120}" y="${base - 20}" width="240" height="20" rx="4" fill="${BLACK}" ${S}/>
    <rect x="${cx + 40}" y="${base - 26}" width="30" height="32" rx="3" fill="none" stroke="#B8A47A" stroke-width="3"/>
    <circle cx="${cx}" cy="${base - 188}" r="9" fill="${BLACK}" ${S}/>
    ${inner}
  </g>`;
// Front: 60 mm woven patch (126 px). Woven, not embroidered, so the small CERTIFIED / HUMAN-LABELLED lines stay sharp.
// Patch ground is Ink, edge is a 1.5 mm cream heat-cut border.
const patch = (cx, cy, size, rot = -6) => place(seal({ fill: INK, edge: CREAM, edgeW: 14 }), cx, cy, size, rot);
const capBackEmb = (cx, cy) => `
  ${txt(cx, cy, "HUMAN-LABELLED", { size: 18, fill: CREAM, weight: 700, ls: 3 })}
  ${txt(cx, cy + 26, "TR-0001", { size: 14, fill: CREAM, weight: 600, ls: 3 })}`;

writeFileSync(OUT + "A04W_cap_front_patch.svg", svg(600, 600, seal({ fill: INK, edge: CREAM, edgeW: 14 }), "A05 Wildcard — cap front woven patch, 60 mm, Ink ground, Cream + Terac Blue"));
writeFileSync(OUT + "A04W_cap_front_view.svg", svg(600, 400, `<g transform="translate(300 300)">${capFront(0, 0, patch(0, -84, 140))}</g>`, "A05 Wildcard — black cap, front view"));
writeFileSync(OUT + "A04W_cap_back_view.svg", svg(600, 400, `<g transform="translate(300 330)">${capBack(0, 0, capBackEmb(0, -118))}</g>`, "A05 Wildcard — black cap, back view"));

// ---------- Board ----------
const W = 2300, H = 1500;
const board = `
  <rect width="${W}" height="${H}" fill="${BG}"/>
  ${mark(116, 112, 46, BLUE)}
  ${txt(156, 128, "Terac Drop 01 — CLAIMED", { size: 34, fill: INK, weight: 700, anchor: "start", ls: -0.5 })}
  ${txt(W - 100, 128, "A05 · Wildcard · GROUND TRUTH edition", { size: 22, fill: INK, weight: 500, anchor: "end" })}
  ${txt(100, 196, "The GROUND TRUTH sticker, grown into a black tote and cap. Ground truth is what AI is checked against, and it always comes from a person.", { size: 20, fill: INK, weight: 500, anchor: "start" })}

  <defs>
    <clipPath id="wtf"><rect x="100" y="330" width="540" height="720" rx="14"/></clipPath>
    <clipPath id="wtb"><rect x="720" y="330" width="540" height="720" rx="14"/></clipPath>
    <clipPath id="wc"><rect x="1440" y="330" width="760" height="570" rx="14"/></clipPath>
  </defs>

  ${txt(100, 300, "TOTE · FRONT (STUDIO)", { size: 16, fill: INK, weight: 700, anchor: "start", ls: 3 })}
  <image href="${embedJpg("A04W_3d_tote_front.png", 1000)}" x="100" y="330" width="540" height="720" preserveAspectRatio="xMidYMid slice" clip-path="url(#wtf)"/>
  ${dim(100, 1084, 640, 1084, "380 mm")}

  ${txt(720, 300, "TOTE · BACK (STUDIO)", { size: 16, fill: INK, weight: 700, anchor: "start", ls: 3 })}
  <image href="${embedJpg("A04W_3d_tote_back.png", 1000)}" x="720" y="330" width="540" height="720" preserveAspectRatio="xMidYMid slice" clip-path="url(#wtb)"/>
  ${dim(1290, 330, 1290, 1050, "420 mm", true)}

  <g transform="translate(100 1136)">
    <rect width="1160" height="196" rx="12" fill="${CREAM}"/>
    ${txt(28, 44, "TOTE SPEC · BLACK 12 OZ CANVAS", { size: 14, fill: INK, weight: 700, anchor: "start", ls: 3 })}
    ${txt(28, 86, "Flat-sewn 380 × 420 mm black cotton canvas · 2 spot inks: Cream + Terac Blue (Pantone Blue 072 C) over cream underbase", { size: 16, fill: INK, weight: 500, anchor: "start" })}
    ${txt(28, 120, "Front: 300 mm CERTIFIED GROUND TRUTH seal with cream scallop outline · DROP 01 · WILDCARD · No. TR-0001", { size: 16, fill: INK, weight: 500, anchor: "start" })}
    ${txt(28, 154, "Back: “Ground truth is a person.” · Everyone is an expert in something. · terac.com · HUMAN-LABELLED", { size: 16, fill: INK, weight: 500, anchor: "start" })}
  </g>

  ${txt(1440, 300, "CAP · 3D STUDIO (60 MM WOVEN PATCH)", { size: 16, fill: INK, weight: 700, anchor: "start", ls: 3 })}
  <image href="${embedJpg("A04W_3d_cap.png", 1100)}" x="1440" y="330" width="760" height="570" preserveAspectRatio="xMidYMid slice" clip-path="url(#wc)"/>

  <g transform="translate(1440 936)">
    <rect width="760" height="396" rx="12" fill="${CREAM}"/>
    ${txt(28, 44, "CAP SPEC · BLACK 6-PANEL TWILL", { size: 14, fill: INK, weight: 700, anchor: "start", ls: 3 })}
    ${txt(28, 88, "Black 6-panel unstructured cotton twill · brass slide buckle", { size: 16, fill: INK, weight: 500, anchor: "start" })}
    ${txt(28, 122, "Front: 60 mm laser-cut woven scallop patch (Ink ground, Cream + Terac Blue)", { size: 16, fill: INK, weight: 500, anchor: "start" })}
    ${txt(28, 156, "Woven instead of embroidered so the 3 mm CERTIFIED / HUMAN-LABELLED lines stay sharp", { size: 16, fill: INK, weight: 500, anchor: "start" })}
    ${txt(28, 190, "Back: HUMAN-LABELLED + TR-0001 in cream thread above arch", { size: 16, fill: INK, weight: 500, anchor: "start" })}
    ${txt(28, 224, "Same seal as sticker S04, unaltered", { size: 16, fill: INK, weight: 500, anchor: "start" })}
    <g transform="translate(565 268)">
      <rect width="166" height="96" rx="8" fill="${BLACK}"/>
      ${txt(83, 44, "HUMAN-LABELLED", { size: 12, fill: CREAM, weight: 700, ls: 2 })}
      ${txt(83, 66, "TR-0001", { size: 11, fill: CREAM, weight: 600, ls: 2 })}
    </g>
    ${txt(28, 344, "Back embroidery preview (cream thread on black twill)", { size: 14, fill: INK, weight: 500, anchor: "start" })}
  </g>
  ${txt(100, H - 56, "Wildcard, outside the core drop: same kit (Terac Blue #0A06F7 exact, official mark unaltered, Geist only), on a black base, 2 inks on the tote.", { size: 15, fill: INK, weight: 500, anchor: "start" })}`;
writeFileSync(OUT + "A04W_board_ground-truth-edition.svg", svg(W, H, board, "A05 Wildcard — GROUND TRUTH edition"));
console.log("A05 wildcard written (A04W_ files)");
