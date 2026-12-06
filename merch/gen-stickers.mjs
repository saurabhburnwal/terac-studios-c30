// Terac Drop 01 "CLAIMED" — sticker pack generator (A03)
// Builds each sticker as a standalone SVG plus one A03 sheet SVG.
// Inks per sticker: max 3 (Terac Blue, Cream, Ink). White = die-cut vinyl backing, not an ink.
import { readFileSync, writeFileSync, mkdirSync } from "node:fs";

const OUT = new URL("./out/", import.meta.url).pathname;
mkdirSync(OUT, { recursive: true });

const BLUE = "#0A06F7"; // locked — never change
const CREAM = "#F7F6F2";
const INK = "#111111";
const WHITE = "#FFFFFF";
const FONT = "Geist, Inter, Helvetica, Arial, sans-serif"; // no Geist Mono, by brief

// Official Terac mark path (terac.com/brand/logo.svg), viewBox 139 x 146
const MARK_D = readFileSync(new URL("./brand/logo.svg", import.meta.url), "utf8").match(/ d="([^"]+)"/)[1];

const mark = (cx, cy, h, fill) => {
  const s = h / 146;
  return `<path fill-rule="evenodd" clip-rule="evenodd" fill="${fill}" transform="translate(${(cx - 69.5 * s).toFixed(2)} ${(cy - 73 * s).toFixed(2)}) scale(${s.toFixed(4)})" d="${MARK_D}"/>`;
};

const esc = (t) => t.replace(/&/g, "&amp;").replace(/</g, "&lt;");

// Text set on a circle, one glyph per <text> so Figma keeps it on import (no textPath).
function arcText(str, { cx, cy, r, size, fill, weight = 600, track = 0.9, bottom = false }) {
  const chars = [...str];
  const adv = chars.map((c) => (c === " " ? size * 0.42 : c === "·" ? size * 0.5 : size * 0.68) + track * size * 0.25);
  const total = adv.reduce((a, b) => a + b, 0);
  const span = total / r; // radians
  let acc = 0;
  return chars
    .map((c, i) => {
      const mid = acc + adv[i] / 2;
      acc += adv[i];
      if (c === " ") return "";
      let th, rot, rr;
      if (!bottom) {
        th = -Math.PI / 2 - span / 2 + mid / r;
        rot = (th * 180) / Math.PI + 90;
        rr = r;
      } else {
        th = Math.PI / 2 + span / 2 - mid / r;
        rot = (th * 180) / Math.PI - 90;
        rr = r + size * 0.72; // keep glyphs inside the ring
      }
      const x = cx + rr * Math.cos(th);
      const y = cy + rr * Math.sin(th);
      return `<text x="0" y="0" transform="translate(${x.toFixed(2)} ${y.toFixed(2)}) rotate(${rot.toFixed(2)})" text-anchor="middle" font-family="${FONT}" font-weight="${weight}" font-size="${size}" fill="${fill}">${esc(c)}</text>`;
    })
    .join("");
}

const txt = (x, y, s, { size, fill, weight = 600, anchor = "middle", ls = 0, extra = "" }) =>
  `<text x="${x}" y="${y}" text-anchor="${anchor}" font-family="${FONT}" font-weight="${weight}" font-size="${size}" letter-spacing="${ls}" fill="${fill}" ${extra}>${esc(s)}</text>`;

const svg = (w, h, body, title) =>
  `<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}"><title>${title}</title>${body}</svg>\n`;

// Sampled polygon helpers
const poly = (pts) => "M" + pts.map((p) => p.map((v) => v.toFixed(2)).join(" ")).join("L") + "Z";
const scallop = (cx, cy, R, n, depth) =>
  poly(Array.from({ length: 360 }, (_, i) => {
    const t = (i / 360) * Math.PI * 2;
    const r = R * (1 - depth * (0.5 - 0.5 * Math.cos(n * t)));
    return [cx + r * Math.cos(t), cy + r * Math.sin(t)];
  }));

const stickers = [];

// S01 — CLAIMED seal (hero sticker)
stickers.push({
  id: "S01_claimed-seal", w: 600, h: 600,
  body: `
  <circle cx="300" cy="300" r="290" fill="${WHITE}"/>
  <circle cx="300" cy="300" r="270" fill="${BLUE}"/>
  <circle cx="300" cy="300" r="246" fill="none" stroke="${CREAM}" stroke-width="4"/>
  <circle cx="300" cy="300" r="168" fill="none" stroke="${CREAM}" stroke-width="4"/>
  ${arcText("VERIFIED EXPERT", { cx: 300, cy: 300, r: 196, size: 32, fill: CREAM, weight: 700, track: 1.1 })}
  ${arcText("TR-0001 · CLAIMED", { cx: 300, cy: 300, r: 196, size: 32, fill: CREAM, weight: 700, track: 1.1, bottom: true })}
  <circle cx="92" cy="300" r="7" fill="${CREAM}"/><circle cx="508" cy="300" r="7" fill="${CREAM}"/>
  ${mark(300, 300, 190, CREAM)}`,
});

// S02 — HUMAN IN THE LOOP rubber stamp
stickers.push({
  id: "S02_human-in-the-loop", w: 600, h: 600,
  body: `
  <g transform="rotate(-6 300 300)">
    <rect x="40" y="130" width="520" height="340" rx="34" fill="${WHITE}"/>
    <rect x="58" y="148" width="484" height="304" rx="22" fill="${CREAM}"/>
    <rect x="78" y="168" width="444" height="264" rx="14" fill="none" stroke="${BLUE}" stroke-width="8"/>
    <rect x="94" y="184" width="412" height="232" rx="8" fill="none" stroke="${BLUE}" stroke-width="3"/>
    ${txt(300, 266, "HUMAN", { size: 86, fill: BLUE, weight: 800, ls: 4 })}
    ${txt(300, 340, "IN THE LOOP", { size: 58, fill: BLUE, weight: 700, ls: 3 })}
    <line x1="130" y1="366" x2="470" y2="366" stroke="${BLUE}" stroke-width="3"/>
    ${txt(300, 398, "APPROVED BY 420K+ EXPERTS", { size: 20, fill: BLUE, weight: 600, ls: 3 })}
  </g>`,
});

// S03 — PAID FOR KNOWING postage stamp (perforated)
{
  const x = 110, y = 60, w = 380, h = 480, pr = 11, step = 32;
  let perf = "";
  for (let px = x + 16; px <= x + w - 10; px += step) perf += `<circle cx="${px}" cy="${y}" r="${pr}" fill="${WHITE}"/><circle cx="${px}" cy="${y + h}" r="${pr}" fill="${WHITE}"/>`;
  for (let py = y + 16; py <= y + h - 10; py += step) perf += `<circle cx="${x}" cy="${py}" r="${pr}" fill="${WHITE}"/><circle cx="${x + w}" cy="${py}" r="${pr}" fill="${WHITE}"/>`;
  stickers.push({
    id: "S03_paid-for-knowing", w: 600, h: 600,
    body: `
    <rect x="${x - 22}" y="${y - 22}" width="${w + 44}" height="${h + 44}" rx="18" fill="${WHITE}"/>
    <rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${BLUE}"/>
    ${perf}
    <rect x="${x + 30}" y="${y + 30}" width="${w - 60}" height="${h - 60}" fill="none" stroke="${CREAM}" stroke-width="3"/>
    ${txt(x + 50, y + 82, "TERAC POST", { size: 22, fill: CREAM, weight: 700, anchor: "start", ls: 3 })}
    ${txt(x + w - 50, y + 92, "01", { size: 56, fill: CREAM, weight: 800, anchor: "end" })}
    ${mark(300, 290, 170, CREAM)}
    ${txt(300, y + h - 108, "PAID FOR", { size: 40, fill: CREAM, weight: 800, ls: 3 })}
    ${txt(300, y + h - 62, "KNOWING", { size: 40, fill: CREAM, weight: 800, ls: 3 })}`,
  });
}

// S04 — GROUND TRUTH scalloped seal (ink)
stickers.push({
  id: "S04_ground-truth", w: 600, h: 600,
  body: `
  <path d="${scallop(300, 300, 292, 24, 0.07)}" fill="${WHITE}"/>
  <path d="${scallop(300, 300, 274, 24, 0.075)}" fill="${INK}"/>
  <circle cx="300" cy="300" r="200" fill="none" stroke="${CREAM}" stroke-width="3" stroke-dasharray="2 10" stroke-linecap="round"/>
  ${txt(300, 210, "CERTIFIED", { size: 26, fill: CREAM, weight: 600, ls: 6 })}
  ${txt(300, 300, "GROUND", { size: 70, fill: CREAM, weight: 800, ls: 2 })}
  ${txt(300, 372, "TRUTH", { size: 70, fill: BLUE, weight: 800, ls: 2 })}
  ${txt(300, 428, "HUMAN-LABELLED", { size: 22, fill: CREAM, weight: 600, ls: 5 })}`,
});

// S05 — EVERYONE IS AN EXPERT IN SOMETHING (pill / bumper)
stickers.push({
  id: "S05_everyone-is-an-expert", w: 900, h: 300,
  body: `
  <rect x="10" y="40" width="880" height="220" rx="110" fill="${WHITE}"/>
  <rect x="28" y="58" width="844" height="184" rx="92" fill="${BLUE}"/>
  <circle cx="120" cy="150" r="68" fill="${CREAM}"/>
  ${mark(120, 150, 84, BLUE)}
  ${txt(212, 140, "Everyone is an expert", { size: 50, fill: CREAM, weight: 700, anchor: "start", ls: -1 })}
  ${txt(212, 196, "in something.", { size: 50, fill: CREAM, weight: 700, anchor: "start", ls: -1 })}`,
});

// S06 — ENTRY visa stamp (event collectible)
stickers.push({
  id: "S06_studios-entry", w: 600, h: 600,
  body: `
  <g transform="rotate(5 300 300)">
    <path d="M86 120 H514 L560 166 V434 L514 480 H86 L40 434 V166 Z" fill="${WHITE}"/>
    <path d="M100 138 H500 L542 180 V420 L500 462 H100 L58 420 V180 Z" fill="${CREAM}"/>
    <path d="M112 152 H494 L528 186 V414 L494 448 H112 L72 414 V186 Z" fill="none" stroke="${INK}" stroke-width="6"/>
    ${txt(300, 222, "ENTRY", { size: 30, fill: INK, weight: 700, ls: 12 })}
    ${txt(300, 300, "STUDIOS 01", { size: 70, fill: BLUE, weight: 800, ls: 1 })}
    <line x1="120" y1="326" x2="480" y2="326" stroke="${INK}" stroke-width="3"/>
    ${txt(300, 366, "BENGALURU · 06 DEC 2026", { size: 26, fill: INK, weight: 600, ls: 3 })}
    ${mark(300, 410, 34, INK)}
  </g>`,
});

// S07 — TIER 1 level chip
stickers.push({
  id: "S07_tier-1", w: 600, h: 600,
  body: `
  <rect x="70" y="70" width="460" height="460" rx="110" fill="${WHITE}"/>
  <rect x="88" y="88" width="424" height="424" rx="94" fill="${INK}"/>
  ${txt(300, 178, "EXPERT", { size: 28, fill: CREAM, weight: 600, ls: 10 })}
  ${txt(300, 380, "T1", { size: 220, fill: BLUE, weight: 800, ls: -6 })}
  <rect x="150" y="414" width="300" height="46" rx="23" fill="${BLUE}"/>
  ${txt(300, 446, "TIER 1", { size: 26, fill: CREAM, weight: 700, ls: 6 })}`,
});

// S08 — UNCLAIMED, with UN struck out (the joke of the drop)
stickers.push({
  id: "S08_un-claimed", w: 900, h: 300,
  body: `
  <g transform="rotate(-4 450 150)">
    <rect x="20" y="40" width="860" height="220" rx="26" fill="${WHITE}"/>
    <rect x="38" y="58" width="824" height="184" rx="14" fill="${CREAM}"/>
    <rect x="56" y="76" width="788" height="148" rx="8" fill="none" stroke="${BLUE}" stroke-width="7"/>
    ${/* Split at the UN|C seam (x=256) so the strike stops at N whatever the font metrics. */ ""}
    ${txt(256, 186, "UN", { size: 112, fill: BLUE, weight: 800, ls: 8, anchor: "end" })}
    ${txt(256, 186, "CLAIMED", { size: 112, fill: BLUE, weight: 800, ls: 8, anchor: "start" })}
    <rect x="80" y="120" width="168" height="22" fill="${INK}" transform="rotate(-8 164 131)"/>
  </g>`,
});

// S09 — "You?" unclaimed expert ID (echo of the terac.com hero card)
{
  let bars = "";
  const widths = [3,1,2,1,3,2,1,1,3,1,2,3,1,2,1,3,1,1,2,3,1,2];
  let bx = 196;
  for (const w of widths) { bars += `<rect x="${bx}" y="420" width="${w * 2.4}" height="40" fill="${INK}"/>`; bx += w * 2.4 + 3.4; }
  stickers.push({
    id: "S09_you-unclaimed-id", w: 600, h: 600,
    body: `
    <rect x="140" y="40" width="320" height="520" rx="34" fill="${WHITE}"/>
    <rect x="158" y="58" width="284" height="484" rx="20" fill="${CREAM}"/>
    <path d="M158 78 a20 20 0 0 1 20 -20 h244 a20 20 0 0 1 20 20 v40 h-284 Z" fill="${BLUE}"/>
    <rect x="270" y="70" width="60" height="14" rx="7" fill="${CREAM}"/>
    ${txt(182, 108, "EXPERT", { size: 18, fill: CREAM, weight: 700, anchor: "start", ls: 4 })}
    <circle cx="300" cy="212" r="62" fill="none" stroke="${INK}" stroke-width="3" stroke-dasharray="6 7"/>
    ${txt(300, 236, "?", { size: 72, fill: INK, weight: 700 })}
    ${txt(300, 326, "You?", { size: 44, fill: INK, weight: 800 })}
    <line x1="186" y1="350" x2="414" y2="350" stroke="${INK}" stroke-width="2"/>
    ${txt(206, 390, "? YRS", { size: 15, fill: INK, weight: 600 })}
    ${txt(300, 390, "? STUDIES", { size: 15, fill: INK, weight: 600 })}
    ${txt(396, 390, "$? RATE", { size: 15, fill: INK, weight: 600 })}
    ${bars}
    ${mark(196, 504, 22, BLUE)}
    ${txt(214, 511, "TERAC", { size: 16, fill: BLUE, weight: 700, anchor: "start", ls: 3 })}
    ${txt(414, 511, "TR-????-????", { size: 16, fill: INK, weight: 600, anchor: "end", ls: 1 })}
    <g transform="rotate(-14 380 170)">
      <rect x="318" y="150" width="128" height="38" rx="4" fill="${CREAM}" stroke="${BLUE}" stroke-width="4"/>
      ${txt(382, 177, "CLAIM ME", { size: 18, fill: BLUE, weight: 800, ls: 2 })}
    </g>`,
  });
}

for (const s of stickers) writeFileSync(OUT + `A03_${s.id}.svg`, svg(s.w, s.h, s.body, `Terac Drop 01 — ${s.id}`));

// ---- A03 sheet: 6–10 stickers that work as a set ----
const place = [
  ["S01_claimed-seal", 110, 200, 420, -4],
  ["S05_everyone-is-an-expert", 590, 200, 560, 0],
  ["S03_paid-for-knowing", 1240, 170, 380, 5],
  ["S02_human-in-the-loop", 580, 480, 380, 0],
  ["S04_ground-truth", 990, 520, 330, -6],
  ["S07_tier-1", 1360, 560, 260, 4],
  ["S06_studios-entry", 100, 680, 380, 0],
  ["S08_un-claimed", 500, 860, 580, 0],
  ["S09_you-unclaimed-id", 1150, 820, 340, 6],
];
const byId = Object.fromEntries(stickers.map((s) => [s.id, s]));
const sheetBody = place
  .map(([id, x, y, w, rot]) => {
    const s = byId[id];
    const k = w / s.w, h = s.h * k;
    return `<g transform="translate(${x} ${y}) rotate(${rot} ${w / 2} ${h / 2}) scale(${k.toFixed(4)})">${s.body}</g>`;
  })
  .join("\n");
writeFileSync(
  OUT + "A03_sheet_claimed-sticker-pack.svg",
  svg(1700, 1250, `
  <rect width="1700" height="1250" fill="#E7E6E1"/>
  ${mark(116, 112, 46, BLUE)}
  ${txt(156, 128, "Terac Drop 01 — CLAIMED", { size: 34, fill: INK, weight: 700, anchor: "start", ls: -0.5 })}
  ${txt(1600, 128, "A03 · Sticker pack · 9 pieces · 3 spot inks", { size: 22, fill: INK, weight: 500, anchor: "end" })}
  ${sheetBody}`, "A03 Sticker pack — CLAIMED"),
);

console.log("wrote", stickers.length, "stickers + sheet to", OUT);
