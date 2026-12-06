#!/usr/bin/env node
// Terac brand linter for SVG / HTML / CSS deliverables.
// usage: node brand-check.mjs <file-or-folder> [...]
// FAIL: near-miss Terac Blue, Geist Mono, logo mark with filter/shadow/gradient, logo mark stretched.
// WARN: fonts other than Geist (fallback stack is fine), more than 3 ink-like colours in an SVG
//       (only a hint: board backgrounds and UI greys also count), filters anywhere in a file with the mark.
import { readFileSync, statSync, readdirSync } from "node:fs";
import { join, extname } from "node:path";

const BLUE = [0x0a, 0x06, 0xf7];
const MARK = "M5.53348"; // start of the official mark path (brand/logo.svg)
const files = [];
const walk = (p) => {
  const s = statSync(p);
  if (s.isDirectory()) { for (const f of readdirSync(p)) if (!f.startsWith(".") && f !== "node_modules") walk(join(p, f)); }
  else if ([".svg", ".html", ".htm", ".css"].includes(extname(p).toLowerCase())) files.push(p);
};
process.argv.slice(2).forEach(walk);
if (!files.length) { console.error("usage: brand-check.mjs <file-or-folder> ..."); process.exit(2); }

const hex = (h) => { h = h.replace("#", ""); if (h.length === 3) h = [...h].map((c) => c + c).join(""); return [0, 2, 4].map((i) => parseInt(h.slice(i, i + 2), 16)); };
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
let fails = 0, warns = 0;

for (const f of files) {
  const src = readFileSync(f, "utf8");
  const out = [];
  // 1. Terac Blue must be exact
  const colours = new Map();
  for (const m of src.matchAll(/#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b/g)) {
    const v = "#" + m[1].toUpperCase(); colours.set(v, (colours.get(v) || 0) + 1);
  }
  for (const [c] of colours) {
    const d = dist(hex(c), BLUE);
    if (d > 0 && d < 30) out.push(["FAIL", `near-miss Terac Blue ${c} (use #0A06F7 exactly)`]);
    else if (d >= 30 && d < 70) out.push(["WARN", `blue tint ${c}: fine as a UI state (hover/pressed), never as the brand blue`]);
  }
  for (const m of src.matchAll(/rgba?\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)/g)) {
    const d = dist([+m[1], +m[2], +m[3]], BLUE);
    if (d > 0 && d < 30) out.push(["FAIL", `near-miss Terac Blue ${m[0]})`]);
  }
  // 2. No Geist Mono
  // only font declarations / font links count; rule text like "No Geist Mono" on a board is fine
  if (/font-family\s*[:=]\s*["']?[^;"'>]*Geist\s*Mono|family=Geist\+Mono|GeistMono/i.test(src)) out.push(["FAIL", "uses Geist Mono as a font (banned by the brief)"]);
  // 3. Fonts
  const fams = new Set([...src.matchAll(/font-family\s*[:=]\s*["']?([^;"'>]+)/g)].map((m) => m[1].split(",")[0].trim().replace(/["']/g, "")));
  for (const fam of fams) if (fam && !/^(Geist|inherit|var\()/i.test(fam)) out.push(["WARN", `primary font "${fam}" is not Geist`]);
  // 4. Logo mark: no filter on it, no non-uniform scale
  const marks = [...src.matchAll(/<path[^>]*d="M5\.53348[^>]*>/g)].map((m) => m[0]);
  for (const p of marks) {
    if (/filter=|style="[^"]*filter/.test(p)) out.push(["FAIL", "logo mark has a filter (no shadows/glows)"]);
    if (/fill="url\(/.test(p)) out.push(["FAIL", "logo mark filled with a gradient/pattern"]);
    const sc = p.match(/scale\(\s*([\d.]+)[ ,]+([\d.]+)\s*\)/);
    if (sc && Math.abs(+sc[1] - +sc[2]) > 1e-3) out.push(["FAIL", `logo mark stretched: scale(${sc[1]} ${sc[2]})`]);
    if (/matrix\(/.test(p)) out.push(["WARN", "logo mark uses matrix(): check it is not skewed/stretched"]);
  }
  if (marks.length && /<filter/.test(src)) out.push(["WARN", `file has filters and ${marks.length} logo mark(s): make sure no filter applies to a group containing the mark`]);
  // 5. Ink count hint (SVG artwork files only)
  if (f.endsWith(".svg")) {
    const inks = [...colours.keys()].filter((c) => !["#FFFFFF", "#FFF"].includes(c));
    if (inks.length > 3 && !/board|sheet|mockup|preview/i.test(f)) out.push(["WARN", `${inks.length} colours (${inks.join(" ")}): print art allows max 3 spot inks`]);
  }
  const bad = out.filter((o) => o[0] === "FAIL").length, w = out.length - bad;
  fails += bad; warns += w;
  console.log(`${bad ? "FAIL" : w ? "warn" : "ok  "}  ${f}  (marks: ${marks.length}, fonts: ${[...fams].join("|") || "-"})`);
  for (const [lvl, msg] of out) console.log(`        ${lvl}: ${msg}`);
}
console.log(`\n${files.length} files · ${fails} FAIL · ${warns} warn`);
process.exit(fails ? 1 : 0);
