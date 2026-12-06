// Terac Drop 01 "CLAIMED" — A01 drop board: name, story, hero graphic, how the pieces sit together.
import { readFileSync, writeFileSync } from "node:fs";
import { execFileSync } from "node:child_process";

const OUT = new URL("./out/", import.meta.url).pathname;
const embedJpg = (file) => {
  const b64 = execFileSync("ffmpeg", ["-loglevel", "error", "-i", OUT + file, "-vf", "scale=900:-1", "-f", "image2pipe", "-vcodec", "mjpeg", "-q:v", "4", "-"]).toString("base64");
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
const txt = (x, y, s, { size, fill, weight = 600, anchor = "start", ls = 0 }) =>
  `<text x="${x}" y="${y}" text-anchor="${anchor}" font-family="${FONT}" font-weight="${weight}" font-size="${size}" letter-spacing="${ls}" fill="${fill}">${esc(s)}</text>`;
const lines = (x, y, arr, o, lh) => arr.map((l, i) => txt(x, y + i * lh, l, o)).join("");
const inner = (file) => {
  const raw = readFileSync(OUT + file, "utf8");
  const [, w, h] = raw.match(/viewBox="0 0 (\d+) (\d+)"/);
  return { body: raw.replace(/^<svg[^>]*>/, "").replace(/<\/svg>\s*$/, "").replace(/<title>.*?<\/title>/, ""), w: +w, h: +h };
};
// Fit an embedded SVG into a box (keeps aspect ratio, centred)
const fit = (file, x, y, bw, bh, rot = 0, recolor) => {
  let { body, w, h } = inner(file);
  if (recolor) body = recolor(body);
  const k = Math.min(bw / w, bh / h), dx = x + (bw - w * k) / 2, dy = y + (bh - h * k) / 2;
  return `<g transform="translate(${dx.toFixed(1)} ${dy.toFixed(1)}) rotate(${rot} ${(w * k) / 2} ${(h * k) / 2}) scale(${k.toFixed(4)})">${body}</g>`;
};
// Hero seal: swap blue <-> cream so it reads on the blue panel; drop the die-cut white
const invert = (b) => b.replaceAll(`fill="#FFFFFF"`, `fill="none"`).replaceAll(BLUE, "@@").replaceAll(CREAM, BLUE).replaceAll("@@", CREAM);

const W = 2400, H = 1560;
const card = (x, y, w, h, label, sub, art) => `
  <rect x="${x}" y="${y}" width="${w}" height="${h}" rx="18" fill="${CREAM}"/>
  ${art}
  ${txt(x + 24, y + h - 52, label, { size: 22, fill: INK, weight: 700 })}
  ${txt(x + 24, y + h - 22, sub, { size: 16, fill: INK, weight: 500 })}`;

const body = `
  <rect width="${W}" height="${H}" fill="${BG}"/>
  ${mark(116, 92, 46, BLUE)}
  ${txt(156, 108, "Terac Drop 01 — CLAIMED", { size: 34, fill: INK, weight: 700, ls: -0.5 })}
  ${txt(W - 100, 108, "A01 · Terac Drop 01 · the drop as a whole", { size: 22, fill: INK, weight: 500, anchor: "end" })}

  <!-- HERO -->
  <rect x="100" y="160" width="1000" height="1300" rx="28" fill="${BLUE}"/>
  ${txt(150, 236, "TERAC DROP 01", { size: 26, fill: CREAM, weight: 700, ls: 8 })}
  ${txt(1050, 236, "TR-0001 → TR-9999", { size: 22, fill: CREAM, weight: 600, anchor: "end", ls: 2 })}
  ${fit("A03_S01_claimed-seal.svg", 250, 300, 700, 700, -8, invert)}
  ${txt(600, 1180, "CLAIMED", { size: 186, fill: CREAM, weight: 800, anchor: "middle", ls: -4 })}
  ${txt(600, 1262, "Everyone is an expert in something.", { size: 38, fill: CREAM, weight: 600, anchor: "middle", ls: -0.5 })}
  ${txt(600, 1312, "Now it's on record.", { size: 38, fill: CREAM, weight: 600, anchor: "middle", ls: -0.5 })}
  ${txt(600, 1410, "Hoodie · Tote · Cap · Sticker pack — numbered, stamped, collected", { size: 20, fill: CREAM, weight: 500, anchor: "middle", ls: 1 })}

  <!-- STORY -->
  ${txt(1180, 220, "THE STORY", { size: 18, fill: INK, weight: 700, ls: 4 })}
  ${lines(1180, 276, [
    "On terac.com, every expert ID starts the same way:",
    "stamped UNCLAIMED. Drop 01 is about the moment",
    "that changes.",
  ], { size: 30, fill: INK, weight: 600, ls: -0.5 }, 42)}
  ${lines(1180, 430, [
    "Claim your profile, finish your first study, get your first",
    "stamp. Every piece in the drop is a stamp you can collect,",
    "and the tote is the passport you collect them in. Each piece",
    "carries a TR- serial, like the ID it came from.",
  ], { size: 22, fill: INK, weight: 500 }, 34)}

  <!-- COLLECTION -->
  ${txt(1180, 640, "THE COLLECTION", { size: 18, fill: INK, weight: 700, ls: 4 })}
  <defs>
    <clipPath id="c1"><rect x="1192" y="684" width="241" height="322" rx="12"/></clipPath>
    <clipPath id="c2"><rect x="1477" y="684" width="241" height="322" rx="12"/></clipPath>
    <clipPath id="c3"><rect x="1762" y="684" width="241" height="322" rx="12"/></clipPath>
  </defs>
  ${card(1180, 670, 265, 500, "Hoodie — CLAIMED", "A02 · 400 gsm ecru fleece", `<image href="${embedJpg("A02_3d_hoodie_back.png")}" x="1192" y="684" width="241" height="322" preserveAspectRatio="xMidYMid slice" clip-path="url(#c1)"/>`)}
  ${card(1465, 670, 265, 500, "Tote — Passport", "A04 · 2 inks on canvas", `<image href="${embedJpg("A04_3d_tote_front.png")}" x="1477" y="684" width="241" height="322" preserveAspectRatio="xMidYMid slice" clip-path="url(#c2)"/>`)}
  ${card(1750, 670, 265, 500, "Cap — CLAIMED", "A04 · 70 mm embroidery", `<image href="${embedJpg("A04_3d_cap.png")}" x="1762" y="684" width="241" height="322" preserveAspectRatio="xMidYMid slice" clip-path="url(#c3)"/>`)}
  ${card(2035, 670, 265, 500, "Sticker pack — 9", "A03 · 3 spot inks, kiss-cut", `
    ${fit("A03_S08_un-claimed.svg", 2048, 704, 240, 88, -3)}
    ${fit("A03_S03_paid-for-knowing.svg", 2046, 800, 128, 128, 5)}
    ${fit("A03_S07_tier-1.svg", 2170, 818, 114, 114, -4)}
    ${fit("A03_S05_everyone-is-an-expert.svg", 2050, 940, 236, 78)}`)}

  <!-- SYSTEM -->
  ${txt(1180, 1240, "HOW IT HOLDS TOGETHER", { size: 18, fill: INK, weight: 700, ls: 4 })}
  <rect x="1180" y="1268" width="110" height="110" rx="12" fill="${BLUE}"/>
  <rect x="1300" y="1268" width="110" height="110" rx="12" fill="${INK}"/>
  <rect x="1420" y="1268" width="110" height="110" rx="12" fill="${CANVAS}" stroke="${INK}" stroke-opacity="0.15"/>
  ${txt(1180, 1404, "Terac Blue", { size: 15, fill: INK, weight: 700 })}${txt(1180, 1424, "072 C · #0A06F7", { size: 13, fill: INK, weight: 500 })}
  ${txt(1300, 1404, "Ink", { size: 15, fill: INK, weight: 700 })}${txt(1300, 1424, "#111111", { size: 13, fill: INK, weight: 500 })}
  ${txt(1420, 1404, "Canvas", { size: 15, fill: INK, weight: 700 })}${txt(1420, 1424, "no ink", { size: 13, fill: INK, weight: 500 })}
  ${fit("A03_S01_claimed-seal.svg", 1580, 1262, 120, 120)}
  ${fit("A03_S02_human-in-the-loop.svg", 1700, 1262, 120, 120)}
  ${fit("A03_S03_paid-for-knowing.svg", 1820, 1262, 120, 120)}
  ${fit("A03_S04_ground-truth.svg", 1940, 1262, 120, 120)}
  ${txt(1580, 1404, "Four stamp shapes: seal, rubber stamp, postage, certificate", { size: 15, fill: INK, weight: 600 })}
  ${txt(1580, 1424, "Geist only · official mark, never stretched · max 3 inks per piece", { size: 13, fill: INK, weight: 500 })}
  ${txt(2300, 1340, "UNCLAIMED", { size: 30, fill: INK, weight: 800, anchor: "end", ls: 3 })}
  ${txt(2300, 1372, "→ CLAIMED", { size: 30, fill: BLUE, weight: 800, anchor: "end", ls: 3 })}
  ${txt(2300, 1404, "Ships in a mailer stamped", { size: 13, fill: INK, weight: 500, anchor: "end" })}
  ${txt(2300, 1424, "UNCLAIMED; opened, it's yours.", { size: 13, fill: INK, weight: 500, anchor: "end" })}`;

writeFileSync(OUT + "A01_board_terac-drop-01.svg",
  `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}"><title>A01 Terac Drop 01 — CLAIMED</title>${body}</svg>\n`);
console.log("A01 written");
