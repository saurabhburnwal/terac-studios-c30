// Terac Drop 01 "CLAIMED" — A04 Tote and cap (flats + print/embroidery art)
// Tote: screen print, 2 spot inks (Terac Blue + Ink) on natural canvas. Cream areas = no ink (canvas shows).
// Cap: cream 6-panel, embroidery in Terac Blue. Lockup >= 50 mm; mark-only allowed below 30 mm.
import { readFileSync, writeFileSync } from "node:fs";
import { execFileSync } from "node:child_process";

const OUT = new URL("./out/", import.meta.url).pathname;
const embedJpg = (file, width = 1000) => {
  const b64 = execFileSync("ffmpeg", ["-loglevel", "error", "-i", OUT + file, "-vf", `scale=${width}:-1`, "-f", "image2pipe", "-vcodec", "mjpeg", "-q:v", "4", "-"]).toString("base64");
  return `data:image/jpeg;base64,${b64}`;
};
const BLUE = "#0A06F7", INK = "#111111", CREAM = "#F7F6F2", CANVAS = "#ECE5D3", BG = "#E7E6E1";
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

// Reuse sticker art. For print on canvas, cream becomes canvas (no ink) and the white die-cut border is dropped.
const sticker = (id, forPrint) => {
  let s = readFileSync(OUT + `A03_${id}.svg`, "utf8").replace(/^<svg[^>]*>/, "").replace(/<\/svg>\s*$/, "").replace(/<title>.*?<\/title>/, "");
  if (forPrint) s = s.replaceAll(`fill="#FFFFFF"`, `fill="none"`).replaceAll(CREAM, CANVAS);
  return s;
};
const place = (body, x, y, size, rot = 0, src = 600) =>
  `<g transform="translate(${x} ${y}) rotate(${rot} ${size / 2} ${size / 2}) scale(${(size / src).toFixed(4)})">${body}</g>`;
const dim = (x1, y1, x2, y2, label, vertical = false) => {
  const mx = (x1 + x2) / 2, my = (y1 + y2) / 2;
  return `<g stroke="${INK}" stroke-width="1.2" opacity="0.6"><line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}"/>
  ${vertical ? `<line x1="${x1 - 6}" y1="${y1}" x2="${x1 + 6}" y2="${y1}"/><line x1="${x2 - 6}" y1="${y2}" x2="${x2 + 6}" y2="${y2}"/>`
             : `<line x1="${x1}" y1="${y1 - 6}" x2="${x1}" y2="${y1 + 6}"/><line x1="${x2}" y1="${y2 - 6}" x2="${x2}" y2="${y2 + 6}"/>`}</g>
  ${vertical ? `<text transform="translate(${mx - 10} ${my}) rotate(-90)" text-anchor="middle" font-family="${FONT}" font-size="14" fill="${INK}" opacity="0.7">${label}</text>`
             : txt(mx, my - 10, label, { size: 14, fill: INK, weight: 500 })}`;
};

// ---------- TOTE ----------
// 380 x 420 mm body, drawn at 1.4 px/mm -> 532 x 588
const TW = 532, TH = 588;
const toteBody = (x, y, inner) => `
  <g transform="translate(${x} ${y})">
    <path d="M120 0 C120 -190, ${TW - 120} -190, ${TW - 120} 0" fill="none" stroke="${CANVAS}" stroke-width="34" stroke-linecap="butt"/>
    <path d="M120 0 C120 -190, ${TW - 120} -190, ${TW - 120} 0" fill="none" stroke="${INK}" stroke-width="1.5" stroke-opacity="0.25"/>
    <rect x="0" y="0" width="${TW}" height="${TH}" rx="6" fill="${CANVAS}" stroke="${INK}" stroke-opacity="0.25" stroke-width="1.5"/>
    <line x1="0" y1="22" x2="${TW}" y2="22" stroke="${INK}" stroke-opacity="0.15" stroke-dasharray="4 5"/>
    ${inner}
  </g>`;

// Front: Expert Passport page — 6 slots, 3 stamped, 3 waiting
const slotW = 200, slotH = 118, gx = 46, gy = 122;
let slots = "";
const filled = { 0: ["S01_claimed-seal", -8], 3: ["S03_paid-for-knowing", 6], 4: ["S02_human-in-the-loop", -4] };
for (let i = 0; i < 6; i++) {
  const c = i % 2, r = Math.floor(i / 2);
  const sx = gx + c * (slotW + 40), sy = gy + r * (slotH + 16);
  slots += `<rect x="${sx}" y="${sy}" width="${slotW}" height="${slotH}" rx="6" fill="none" stroke="${INK}" stroke-width="1.6" stroke-dasharray="${filled[i] ? "0" : "5 6"}" stroke-opacity="${filled[i] ? 0.0 : 0.8}"/>`;
  slots += txt(sx + 10, sy + slotH - 10, `0${i + 1}`, { size: 12, fill: INK, weight: 600, anchor: "start", ls: 2 });
  if (filled[i]) slots += place(sticker(filled[i][0], true), sx + slotW / 2 - 66, sy + slotH / 2 - 66, 132, filled[i][1]);
  else slots += txt(sx + slotW / 2, sy + slotH / 2 + 5, "YOUR NEXT STAMP", { size: 13, fill: INK, weight: 600, ls: 2 });
}
const toteFrontArt = `
  ${mark(gx + 14, 70, 26, BLUE)}
  ${txt(gx + 36, 78, "EXPERT PASSPORT", { size: 22, fill: INK, weight: 800, anchor: "start", ls: 3 })}
  ${txt(TW - gx, 78, "No. TR-0001", { size: 16, fill: BLUE, weight: 700, anchor: "end", ls: 2 })}
  <line x1="${gx}" y1="98" x2="${TW - gx}" y2="98" stroke="${INK}" stroke-width="2"/>
  ${slots}
  ${txt(TW / 2, TH - 30, "One stamp for every study you complete.", { size: 15, fill: INK, weight: 500 })}`;

const toteBackArt = `
  ${txt(gx, 190, "Everyone", { size: 60, fill: BLUE, weight: 800, anchor: "start", ls: -2 })}
  ${txt(gx, 256, "is an expert", { size: 60, fill: BLUE, weight: 800, anchor: "start", ls: -2 })}
  ${txt(gx, 322, "in something.", { size: 60, fill: BLUE, weight: 800, anchor: "start", ls: -2 })}
  ${mark(gx + 30, TH - 90, 60, INK)}
  ${txt(gx + 72, TH - 82, "terac.com", { size: 20, fill: INK, weight: 600, anchor: "start" })}
  ${txt(TW - gx, TH - 82, "DROP 01 — CLAIMED", { size: 14, fill: INK, weight: 700, anchor: "end", ls: 2 })}`;

writeFileSync(OUT + "A04_tote_front_print.svg", svg(TW, TH, `<rect width="${TW}" height="${TH}" fill="${CANVAS}"/>${toteFrontArt}`, "A04 Tote — front print (2 inks)"));
writeFileSync(OUT + "A04_tote_back_print.svg", svg(TW, TH, `<rect width="${TW}" height="${TH}" fill="${CANVAS}"/>${toteBackArt}`, "A04 Tote — back print (2 inks)"));

// ---------- CAP ----------
// Front view of a 6-panel cap. Cap width ~ 200 mm drawn at 2.1 px/mm.
const capFront = (cx, base, inner) => `
  <g>
    <path d="M${cx - 230} ${base} C${cx - 236} ${base - 250}, ${cx + 236} ${base - 250}, ${cx + 230} ${base} Z" fill="${CREAM}" stroke="${INK}" stroke-opacity="0.35" stroke-width="2"/>
    <path d="M${cx} ${base - 186} C${cx - 70} ${base - 150}, ${cx - 104} ${base - 70}, ${cx - 110} ${base}" fill="none" stroke="${INK}" stroke-opacity="0.25" stroke-width="1.5"/>
    <path d="M${cx} ${base - 186} C${cx + 70} ${base - 150}, ${cx + 104} ${base - 70}, ${cx + 110} ${base}" fill="none" stroke="${INK}" stroke-opacity="0.25" stroke-width="1.5"/>
    <circle cx="${cx}" cy="${base - 188}" r="9" fill="${CREAM}" stroke="${INK}" stroke-opacity="0.35" stroke-width="2"/>
    <path d="M${cx - 250} ${base - 2} C${cx - 200} ${base + 92}, ${cx + 200} ${base + 92}, ${cx + 250} ${base - 2} C${cx + 160} ${base + 22}, ${cx - 160} ${base + 22}, ${cx - 250} ${base - 2} Z" fill="${CREAM}" stroke="${INK}" stroke-opacity="0.35" stroke-width="2"/>
    ${inner}
  </g>`;
const capBack = (cx, base, inner) => `
  <g>
    <path d="M${cx - 230} ${base} C${cx - 236} ${base - 250}, ${cx + 236} ${base - 250}, ${cx + 230} ${base} Z" fill="${CREAM}" stroke="${INK}" stroke-opacity="0.35" stroke-width="2"/>
    <path d="M${cx} ${base - 186} L${cx} ${base - 70}" stroke="${INK}" stroke-opacity="0.25" stroke-width="1.5"/>
    <path d="M${cx - 80} ${base} C${cx - 80} ${base - 80}, ${cx + 80} ${base - 80}, ${cx + 80} ${base} Z" fill="${BG}" stroke="${INK}" stroke-opacity="0.35" stroke-width="2"/>
    <rect x="${cx - 120}" y="${base - 20}" width="240" height="20" rx="4" fill="${CREAM}" stroke="${INK}" stroke-opacity="0.35" stroke-width="2"/>
    <rect x="${cx + 40}" y="${base - 26}" width="30" height="32" rx="3" fill="none" stroke="${INK}" stroke-opacity="0.6" stroke-width="3"/>
    <circle cx="${cx}" cy="${base - 188}" r="9" fill="${CREAM}" stroke="${INK}" stroke-opacity="0.35" stroke-width="2"/>
    ${inner}
  </g>`;
// Front embroidery: stamp-frame lockup "mark + CLAIMED", 70 mm wide x 26 mm (at 2.1 px/mm -> 147 x 55)
const capFrontEmb = (cx, cy) => `
  <rect x="${cx - 88}" y="${cy - 27}" width="176" height="54" rx="6" fill="none" stroke="${BLUE}" stroke-width="4"/>
  ${mark(cx - 62, cy, 32, BLUE)}
  ${txt(cx - 38, cy + 9, "CLAIMED", { size: 24, fill: BLUE, weight: 800, anchor: "start", ls: 1 })}`;
// Back embroidery above strap: serial
const capBackEmb = (cx, cy) => txt(cx, cy, "TR-0001", { size: 20, fill: BLUE, weight: 700, ls: 3 });

writeFileSync(OUT + "A04_cap_front_embroidery.svg", svg(320, 140, `${capFrontEmb(160, 70)}`, "A04 Cap — front embroidery, 70 x 26 mm, Terac Blue thread"));

// ---------- A04 presentation board (studio + 3D renders, matching A05 layout) ----------
const W = 2300, H = 1500;
const board = `
  <rect width="${W}" height="${H}" fill="${BG}"/>
  ${mark(116, 112, 46, BLUE)}
  ${txt(156, 128, "Terac Drop 01 — CLAIMED", { size: 34, fill: INK, weight: 700, anchor: "start", ls: -0.5 })}
  ${txt(W - 100, 128, "A04 · Tote and cap · a pair", { size: 22, fill: INK, weight: 500, anchor: "end" })}
  ${txt(100, 196, "The tote is an expert passport: one stamp per study. The cap carries the stamp you get first — CLAIMED.", { size: 20, fill: INK, weight: 500, anchor: "start" })}

  <defs>
    <clipPath id="atf"><rect x="100" y="330" width="540" height="720" rx="14"/></clipPath>
    <clipPath id="atb"><rect x="720" y="330" width="540" height="720" rx="14"/></clipPath>
    <clipPath id="ac1"><rect x="1440" y="330" width="760" height="390" rx="14"/></clipPath>
    <clipPath id="ac2"><rect x="1440" y="736" width="760" height="174" rx="12"/></clipPath>
  </defs>

  ${txt(100, 300, "TOTE · FRONT (STUDIO)", { size: 16, fill: INK, weight: 700, anchor: "start", ls: 3 })}
  <image href="${embedJpg("A04_3d_tote_front.png", 1000)}" x="100" y="330" width="540" height="720" preserveAspectRatio="xMidYMid slice" clip-path="url(#atf)"/>
  ${dim(100, 1084, 640, 1084, "380 mm")}

  ${txt(720, 300, "TOTE · BACK (STUDIO)", { size: 16, fill: INK, weight: 700, anchor: "start", ls: 3 })}
  <image href="${embedJpg("A04_3d_tote_back.png", 1000)}" x="720" y="330" width="540" height="720" preserveAspectRatio="xMidYMid slice" clip-path="url(#atb)"/>
  ${dim(1290, 330, 1290, 1050, "420 mm", true)}

  <g transform="translate(100 1136)">
    <rect width="1160" height="196" rx="12" fill="${CREAM}"/>
    ${txt(28, 44, "TOTE SPEC · NATURAL 12 OZ CANVAS", { size: 14, fill: INK, weight: 700, anchor: "start", ls: 3 })}
    ${txt(28, 86, "Flat-sewn 380 × 420 mm natural cotton canvas · 2 spot inks: Terac Blue (Pantone Blue 072 C) + Ink", { size: 16, fill: INK, weight: 500, anchor: "start" })}
    ${txt(28, 120, "Front: Expert Passport TR-0001 with 6 stamp slots (3 stamped, 3 left blank as “YOUR NEXT STAMP”)", { size: 16, fill: INK, weight: 500, anchor: "start" })}
    ${txt(28, 154, "Back: “Everyone is an expert in something.” · terac.com · DROP 01 — CLAIMED · canvas shows through", { size: 16, fill: INK, weight: 500, anchor: "start" })}
  </g>

  ${txt(1440, 300, "CAP · 3D STUDIO (70 MM EMBROIDERY)", { size: 16, fill: INK, weight: 700, anchor: "start", ls: 3 })}
  <image href="${embedJpg("A04_3d_cap.png", 1100)}" x="1440" y="330" width="760" height="390" preserveAspectRatio="xMidYMid slice" clip-path="url(#ac1)"/>
  <image href="${embedJpg("A04_cap_detail.png", 1100)}" x="1440" y="736" width="760" height="174" preserveAspectRatio="xMidYMid slice" clip-path="url(#ac2)"/>

  <g transform="translate(1440 936)">
    <rect width="760" height="396" rx="12" fill="${CREAM}"/>
    ${txt(28, 44, "CAP SPEC · CREAM 6-PANEL TWILL", { size: 14, fill: INK, weight: 700, anchor: "start", ls: 3 })}
    ${txt(28, 88, "Cream 6-panel, unstructured brushed cotton twill, brass slide buckle", { size: 16, fill: INK, weight: 500, anchor: "start" })}
    ${txt(28, 122, "Front: flat embroidery, Terac Blue thread — CLAIMED stamp lockup 70 × 26 mm (≥ 50 mm rule)", { size: 16, fill: INK, weight: 500, anchor: "start" })}
    ${txt(28, 156, "Back: TR-0001 serial in Terac Blue thread above the arch, 6 mm caps", { size: 16, fill: INK, weight: 500, anchor: "start" })}
    ${txt(28, 190, "Under-brim print: “Everyone is an expert in something.”", { size: 16, fill: INK, weight: 500, anchor: "start" })}
    <g transform="translate(565 268)">
      <rect width="166" height="96" rx="8" fill="#FFFFFF" stroke="${INK}" stroke-opacity="0.14"/>
      ${txt(83, 55, "TR-0001", { size: 16, fill: BLUE, weight: 700, ls: 3 })}
    </g>
    ${txt(28, 344, "Back embroidery preview (Terac Blue thread on cream twill)", { size: 14, fill: INK, weight: 500, anchor: "start" })}
  </g>
  ${txt(100, H - 70, "Every piece follows the brand kit: Terac Blue #0A06F7 exact, official mark unaltered, Geist only, max 3 inks.", { size: 15, fill: INK, weight: 500, anchor: "start" })}`;
writeFileSync(OUT + "A04_board_tote-and-cap.svg", svg(W, H, board, "A04 Tote and cap — CLAIMED"));
console.log("A04 written");

// Standalone cap views for reuse on the A01 drop board
writeFileSync(OUT + "A04_cap_front_view.svg", svg(600, 400, `<g transform="translate(300 300)">${capFront(0, 0, capFrontEmb(0, -86))}</g>`, "A04 Cap — front view"));
writeFileSync(OUT + "A04_cap_back_view.svg", svg(600, 400, `<g transform="translate(300 330)">${capBack(0, 0, capBackEmb(0, -100))}</g>`, "A04 Cap — back view"));
