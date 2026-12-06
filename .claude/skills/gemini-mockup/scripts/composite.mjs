#!/usr/bin/env node
// Put EXACT artwork onto a photo (AI-generated or real) with a 4-point perspective warp,
// then let the fabric's light and shadow show through (multiply). The artwork pixels come from
// your own PNG/SVG, so Terac Blue and the logo are never redrawn by the model.
//
// usage: node composite.mjs --photo base.png --out mockup.html
//          --art print.png --quad x1,y1,x2,y2,x3,y3,x4,y4 [--blend multiply] [--opacity 0.96]
//          [--art other.png --quad ...]            (repeat --art/--quad pairs for more placements)
// quad = photo pixel corners of the placement: top-left, top-right, bottom-right, bottom-left.
// Then render:  headless-render/scripts/render.sh mockup.html mockup.png <photoW> <photoH>
// Tip: find corners by opening base.png with Read (it shows pixel size), or render a grid overlay
//      first with --grid to read coordinates off the image.
import { readFileSync, writeFileSync } from "node:fs";
import { resolve, dirname, extname } from "node:path";

const a = process.argv.slice(2);
const one = (k, d) => { const i = a.indexOf(k); return i >= 0 ? a[i + 1] : d; };
const many = (k) => a.flatMap((x, i) => (x === k ? [a[i + 1]] : []));

function size(p) { // PNG, JPEG, SVG (viewBox) dimensions without dependencies
  const b = readFileSync(p);
  if (b.readUInt32BE(0) === 0x89504e47) return [b.readUInt32BE(16), b.readUInt32BE(20)];
  if (b[0] === 0xff && b[1] === 0xd8) {
    let o = 2;
    while (o < b.length) { const m = b[o + 1], len = b.readUInt16BE(o + 2); if (m >= 0xc0 && m <= 0xcf && ![0xc4, 0xc8, 0xcc].includes(m)) return [b.readUInt16BE(o + 7), b.readUInt16BE(o + 5)]; o += 2 + len; }
  }
  const s = b.toString("utf8"), vb = s.match(/viewBox="[\d.\s-]*?([\d.]+)\s+([\d.]+)"/);
  if (vb) return [+vb[1], +vb[2]];
  throw new Error("unknown image size: " + p);
}
// homography mapping (0,0),(w,0),(w,h),(0,h) -> quad, as CSS matrix3d
function matrix3d(w, h, q) {
  const src = [[0, 0], [w, 0], [w, h], [0, h]], A = [], B = [];
  for (let i = 0; i < 4; i++) {
    const [x, y] = src[i], [u, v] = [q[2 * i], q[2 * i + 1]];
    A.push([x, y, 1, 0, 0, 0, -u * x, -u * y]); B.push(u);
    A.push([0, 0, 0, x, y, 1, -v * x, -v * y]); B.push(v);
  }
  for (let c = 0; c < 8; c++) { // gaussian elimination
    let p = c; for (let r = c + 1; r < 8; r++) if (Math.abs(A[r][c]) > Math.abs(A[p][c])) p = r;
    [A[c], A[p]] = [A[p], A[c]]; [B[c], B[p]] = [B[p], B[c]];
    for (let r = 0; r < 8; r++) if (r !== c) { const f = A[r][c] / A[c][c]; for (let k = c; k < 8; k++) A[r][k] -= f * A[c][k]; B[r] -= f * B[c]; }
  }
  const [h0, h1, h2, h3, h4, h5, h6, h7] = B.map((v, i) => v / A[i][i]);
  return `matrix3d(${[h0, h3, 0, h6, h1, h4, 0, h7, 0, 0, 1, 0, h2, h5, 0, 1].map((n) => +n.toFixed(10)).join(",")})`;
}

const photo = resolve(one("--photo")), out = resolve(one("--out", "mockup.html"));
const [PW, PH] = size(photo);
const arts = many("--art"), quads = many("--quad");
if (arts.length !== quads.length) throw new Error("each --art needs a --quad");
const blend = one("--blend", "multiply"), opacity = one("--opacity", "0.96");
const layers = arts.map((p, i) => {
  const art = resolve(p), [w, h] = size(art), q = quads[i].split(",").map(Number);
  if (q.length !== 8) throw new Error("--quad needs 8 numbers");
  return `<img src="file://${art}" style="position:absolute;left:0;top:0;width:${w}px;height:${h}px;transform-origin:0 0;transform:${matrix3d(w, h, q)};mix-blend-mode:${blend};opacity:${opacity}">`;
}).join("\n");
const grid = a.includes("--grid") ? `<svg style="position:absolute;inset:0" width="${PW}" height="${PH}">${Array.from({ length: Math.ceil(PW / 100) }, (_, i) => `<line x1="${i * 100}" y1="0" x2="${i * 100}" y2="${PH}" stroke="red" stroke-width="1"/><text x="${i * 100 + 3}" y="14" fill="red" font-size="13">${i * 100}</text>`).join("")}${Array.from({ length: Math.ceil(PH / 100) }, (_, i) => `<line x1="0" y1="${i * 100}" x2="${PW}" y2="${i * 100}" stroke="red" stroke-width="1"/><text x="3" y="${i * 100 - 3}" fill="red" font-size="13">${i * 100}</text>`).join("")}</svg>` : "";
writeFileSync(out, `<!doctype html><html><head><meta charset="utf-8"><style>html,body{margin:0;overflow:hidden}#s{position:relative;width:${PW}px;height:${PH}px;isolation:isolate}</style></head>
<body><div id="s"><img src="file://${photo}" style="position:absolute;left:0;top:0;width:${PW}px;height:${PH}px">
${layers}${grid}</div></body></html>`);
console.log(`wrote ${out} · render at ${PW} x ${PH}`);
