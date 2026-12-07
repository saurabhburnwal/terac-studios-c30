// Terac Drop 01 "CLAIMED" — A02 Hoodie (flats front/back, sleeve, on a person, print/embroidery art)
// Ecru heavyweight hoodie. Back + sleeve: screen print, 2 spot inks max (Terac Blue + Ink). Ecru areas = no ink.
// Front: left-chest flat embroidery, Terac Blue thread, CLAIMED stamp lockup 80 x 28 mm (>= 50 mm lockup rule).
// Helpers copied from gen-tote-cap.mjs (do not import: that file writes its own outputs when run).
// Garment geometry is drawn in mm (origin = centre of neck at shoulder line), then scaled onto the board.
import { readFileSync, writeFileSync } from "node:fs";
import { execFileSync } from "node:child_process";

const OUT = new URL("./out/", import.meta.url).pathname;
const embedJpg = (file, width = 1200) => {
  const b64 = execFileSync("ffmpeg", ["-loglevel", "error", "-i", OUT + file, "-vf", `scale=${width}:-1`, "-f", "image2pipe", "-vcodec", "mjpeg", "-q:v", "4", "-"]).toString("base64");
  return `data:image/jpeg;base64,${b64}`;
};
const BLUE = "#0A06F7", INK = "#111111", CREAM = "#F7F6F2", BG = "#E7E6E1";
const ECRU = "#ECE5D3", ECRU_SHADE = "#DCD3BE"; // garment colour (not an ink) + inside-of-hood shade
const FONT = "Geist, Inter, Helvetica, Arial, sans-serif"; // no Geist Mono, by brief
const MARK_D = readFileSync(new URL("./brand/logo.svg", import.meta.url), "utf8").match(/ d="([^"]+)"/)[1];
// Official mark, uniform scale only (never stretched), flat fill only.
const mark = (cx, cy, h, fill) => {
  const s = h / 146;
  return `<path fill-rule="evenodd" fill="${fill}" transform="translate(${(cx - 69.5 * s).toFixed(2)} ${(cy - 73 * s).toFixed(2)}) scale(${s.toFixed(4)})" d="${MARK_D}"/>`;
};
const esc = (t) => t.replace(/&/g, "&amp;").replace(/</g, "&lt;");
const txt = (x, y, s, { size, fill, weight = 600, anchor = "middle", ls = 0 }) =>
  `<text x="${x}" y="${y}" text-anchor="${anchor}" font-family="${FONT}" font-weight="${weight}" font-size="${size}" letter-spacing="${ls}" fill="${fill}">${esc(s)}</text>`;
const svg = (w, h, body, title) =>
  `<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}"><title>${title}</title>${body}</svg>\n`;
const sticker = (id) =>
  readFileSync(OUT + `A03_${id}.svg`, "utf8").replace(/^<svg[^>]*>/, "").replace(/<\/svg>\s*$/, "").replace(/<title>.*?<\/title>/, "")
    .replaceAll(`fill="#FFFFFF"`, `fill="none"`).replaceAll(CREAM, ECRU); // print: no die-cut white, cream = garment (no ink)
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
const callout = (x1, y1, x2, y2, label, anchor = "start") => `
  <g stroke="${INK}" stroke-width="1.2" opacity="0.6"><circle cx="${x1}" cy="${y1}" r="3" fill="${INK}"/><line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}"/></g>
  ${txt(x2 + (anchor === "start" ? 8 : -8), y2 + 5, label, { size: 14, fill: INK, weight: 500, anchor })}`;

// ---------- PRINT / EMBROIDERY ART (units = mm) ----------
// Front, left chest: stamp-frame lockup, 80 x 28 mm, flat embroidery, Terac Blue thread.
const EMB_W = 80, EMB_H = 28;
const chestEmb = (cx, cy) => `
  <rect x="${cx - EMB_W / 2 + 0.8}" y="${cy - EMB_H / 2 + 0.8}" width="${EMB_W - 1.6}" height="${EMB_H - 1.6}" rx="2.5" fill="none" stroke="${BLUE}" stroke-width="1.6"/>
  ${mark(cx - 28, cy, 16, BLUE)}
  ${txt(cx - 17, cy + 4, "CLAIMED", { size: 11, fill: BLUE, weight: 800, anchor: "start", ls: 0.3 })}`;

// Back: 280 x 360 mm, 2 inks. The CLAIMED seal (A03 S01) as the hero, ecru knocks out of the blue.
const BP_W = 280, BP_H = 360;
const backPrint = (x, y) => `<g transform="translate(${x} ${y})">
  ${txt(BP_W / 2, 13, "TERAC DROP 01", { size: 13, fill: INK, weight: 700, ls: 4 })}
  ${place(sticker("S01_claimed-seal"), BP_W / 2 - 122, 22, 244)}
  ${txt(BP_W / 2, 304, "CLAIMED", { size: 58, fill: BLUE, weight: 800, ls: -1.5 })}
  ${txt(BP_W / 2, 332, "Everyone is an expert in something.", { size: 14.5, fill: INK, weight: 600 })}
  ${txt(BP_W / 2, 354, "No. TR-0001", { size: 11, fill: INK, weight: 700, ls: 3 })}
</g>`;

// Left sleeve: 30 x 320 mm strip, 1 ink (Terac Blue), reads shoulder -> cuff. Drawn horizontal, rotated on the garment.
const SL_W = 320, SL_H = 30;
const sleeveArt = (x, y) => `<g transform="translate(${x} ${y})">
  ${mark(13, SL_H / 2, 24, BLUE)}
  ${txt(34, SL_H / 2 + 6.3, "VERIFIED EXPERT · TR-0001", { size: 18, fill: BLUE, weight: 800, anchor: "start", ls: 1.2 })}
</g>`;

// ---------- GARMENT (mm) ----------
const LINE = `stroke="${INK}" stroke-opacity="0.35" stroke-width="2.4" stroke-linejoin="round"`;
const SEAM = `stroke="${INK}" stroke-opacity="0.22" stroke-width="1.8" fill="none"`;
// spread = how far the cuff sits outside the shoulder (flat = splayed, person = hanging)
// spread < 0 = arms hanging on a person: sleeves overlap the body sides and are drawn over it.
const sleeveGeo = (side, spread) => {
  if (spread < 0) return { sx: side * 300, outer: [side * 300, 40, side * 400, 640], inner: [side * 262, 240, side * 318, 650],
    oe: `${side * 362} 350`, ie: `${side * 304} 400` }; // elbow points: slight bend, gap to the body below the elbow
  const sx = side * 300, ox = side * (300 + spread), ix = side * (300 + spread * 0.35 + 4);
  return { sx, ox, ix, outer: [sx, 40, ox, 640], inner: [side * 300, 260, ix, 650] };
};
const sleeve = (side, spread) => {
  const g = sleeveGeo(side, spread), [, , ox, oy] = g.outer, [, , ix, iy] = g.inner;
  const dx = side * 12;
  return `<path d="M${g.sx} 40 ${g.oe ? `L${g.oe}` : ""} L${ox} ${oy} L${ix} ${iy} ${g.ie ? `L${g.ie}` : ""} L${g.inner[0]} ${g.inner[1]} Z" fill="${ECRU}" ${LINE}/>
    <path d="M${ox} ${oy} L${ox + dx * 0.3} ${oy + 70} L${ix + dx * 0.3} ${iy + 70} L${ix} ${iy} Z" fill="${ECRU}" ${LINE}/>
    ${[0.25, 0.5, 0.75].map((t) => `<line x1="${ox + (ix - ox) * t}" y1="${oy + (iy - oy) * t + 4}" x2="${ox + (ix - ox) * t + dx * 0.3}" y2="${oy + (iy - oy) * t + 66}" ${SEAM}/>`).join("")}`;
};
// Sleeve print placed along the wearer's-left sleeve, 80 mm below the shoulder seam, centred on the sleeve.
const sleeveAxis = (side, spread, along) => {
  const g = sleeveGeo(side, spread);
  const ax = (g.outer[0] + g.inner[0]) / 2 + side * 6, ay = (g.outer[1] + g.inner[1]) / 2; // sleeve centre line near the top
  const bx = (g.outer[2] + g.inner[2]) / 2, by = 645;
  const ang = (Math.atan2(by - ay, bx - ax) * 180) / Math.PI;
  const t = along / Math.hypot(bx - ax, by - ay);
  return { ang, px: ax + (bx - ax) * t, py: ay + (by - ay) * t };
};
const sleevePrint = (side, spread) => {
  const { ang, px, py } = sleeveAxis(side, spread, 80);
  return `<g transform="translate(${px.toFixed(1)} ${py.toFixed(1)}) rotate(${ang.toFixed(2)}) translate(0 ${-SL_H / 2})">${sleeveArt(0, 0)}</g>`;
};
const bodyPath = `M-90 0 L-300 40 L-300 650 L300 650 L300 40 L90 0`;
const rib = `<path d="M-288 650 L288 650 L286 720 L-286 720 Z" fill="${ECRU}" ${LINE}/>
  ${Array.from({ length: 23 }, (_, i) => `<line x1="${-264 + i * 24}" y1="656" x2="${-264 + i * 24}" y2="714" ${SEAM}/>`).join("")}`;

const hood = `
  <path d="M-90 0 C-175 -40, -160 -232, 0 -236 C160 -232, 175 -40, 90 0 Z" fill="${ECRU}" ${LINE}/>
  <path d="M-84 -4 C-120 -90, -86 -188, 0 -192 C86 -188, 120 -90, 84 -4 Z" fill="${ECRU_SHADE}"/>`;
// Mockup-only fabric shading (gradients defined in the mockup SVG). Drawn under the prints, never over the mark.
const FOLD = `fill="none" stroke="${INK}" stroke-opacity="0.07" stroke-width="9" stroke-linecap="round"`;
const shadeSleeves = (spread) => [-1, 1].map((sd) => {
  const g = sleeveGeo(sd, spread), e1 = sleeveAxis(sd, spread, 290), e2 = sleeveAxis(sd, spread, 330);
  return `<path d="M${g.sx} 40 ${g.oe ? `L${g.oe}` : ""} L${g.outer[2]} ${g.outer[3]} L${g.inner[2]} ${g.inner[3]} ${g.ie ? `L${g.ie}` : ""} L${g.inner[0]} ${g.inner[1]} Z" fill="url(#shH)"/>
    <path d="M${e1.px - 16} ${e1.py} q16 10 32 3" ${FOLD}/><path d="M${e2.px - 13} ${e2.py} q13 8 26 2" ${FOLD}/>`;
}).join("");
const shadeBody = `<path d="${bodyPath} Z" fill="url(#shH)"/><path d="${bodyPath} Z" fill="url(#shV)"/>
  <path d="M-288 652 L288 652 L286 720 L-286 720 Z" fill="url(#shH)"/>`;
const hoodieFront = ({ spread = 130, inner = "", withHood = true, shade = false } = {}) => `
  ${withHood ? hood : ""}
  ${spread >= 0 ? sleeve(-1, spread) + sleeve(1, spread) : ""}
  <path d="${bodyPath} Z" fill="${ECRU}" ${LINE}/>
  <path d="M-90 0 C-70 60, -20 70, 0 72 C20 70, 70 60, 90 0" fill="none" ${LINE}/>
  <path d="M-92 2 C-60 30, -10 50, 14 72" ${SEAM}/><path d="M92 2 C60 30, 10 50, -14 72" ${SEAM}/>
  <circle cx="-34" cy="66" r="4" fill="none" ${LINE}/><circle cx="34" cy="66" r="4" fill="none" ${LINE}/>
  <path d="M-34 70 C-36 120, -40 170, -42 236" fill="none" stroke="${INK}" stroke-opacity="0.45" stroke-width="3"/>
  <path d="M34 70 C36 120, 40 170, 42 236" fill="none" stroke="${INK}" stroke-opacity="0.45" stroke-width="3"/>
  <path d="M-150 420 L150 420 C176 488, 206 560, 222 650 L-222 650 C-206 560, -176 488, -150 420 Z" fill="none" ${LINE}/>
  <path d="M-150 420 C-176 488, -206 560, -222 650" ${SEAM} transform="translate(8 0)"/>
  <path d="M150 420 C176 488, 206 560, 222 650" ${SEAM} transform="translate(-8 0)"/>
  ${rib}
  ${spread < 0 ? sleeve(-1, spread) + sleeve(1, spread) : ""}
  ${shade ? shadeSleeves(spread) + shadeBody + `<path d="M-146 426 L146 426" ${FOLD}/><path d="M-88 6 C-68 62, -20 74, 0 76 C20 74, 68 62, 88 6" ${FOLD}/>` : ""}
  ${chestEmb(130, 175)}
  ${sleevePrint(1, spread)}
  ${inner}`;

const hoodieBack = ({ spread = 130, inner = "", shade = false } = {}) => `
  ${spread >= 0 ? sleeve(-1, spread) + sleeve(1, spread) : ""}
  <path d="${bodyPath} Z" fill="${ECRU}" ${LINE}/>
  <path d="M-90 0 C-40 16, 40 16, 90 0" fill="none" ${LINE}/>
  ${rib}
  ${spread < 0 ? sleeve(-1, spread) + sleeve(1, spread) : ""}
  ${shade ? shadeSleeves(spread) + shadeBody : ""}
  ${backPrint(-BP_W / 2, 260)}
  ${sleevePrint(-1, spread)}
  <path d="M-92 0 C-170 30, -176 160, -110 214 C-60 252, 60 252, 110 214 C176 160, 170 30, 92 0 C40 18, -40 18, -92 0 Z" fill="${ECRU}" ${LINE}/>
  <line x1="0" y1="14" x2="0" y2="243" ${SEAM}/>
  ${shade ? `<path d="M-92 0 C-170 30, -176 160, -110 214 C-60 252, 60 252, 110 214 C176 160, 170 30, 92 0 C40 18, -40 18, -92 0 Z" fill="url(#shH)"/><path d="M-104 222 C-56 262, 56 262, 104 222" ${FOLD}/>` : ""}
  ${inner}`;

// ---------- ON A PERSON: real body contours, a woman (front view) and a man (back view) ----------
// Units mm, origin = base of the neck (centre), y down. Heights follow standard ratios of stature H:
// neck base 0.82H, elbow 0.63H, wrist 0.485H, crotch 0.47H, fingertip 0.38H, knee 0.285H.
// Same hoodie, same print positions as the flats: chest lockup 80 x 28 mm, back seal 260 mm below the collar,
// sleeve strip from 80 mm below the shoulder seam. Prints are drawn last and stay flat.
const body = (o) => {
  const floor = Math.round(0.82 * o.H);
  return { ...o, floor, el: floor - Math.round(0.63 * o.H), kn: floor - Math.round(0.285 * o.H), AY: floor - 58 };
};
const HER = body({ H: 1680, k: 0.9, nw: 54, sy: 30, S: 194, A: 196, ay: 196, B: 224, RW: 212, RT: 612, RB: 668, CT: 552, CB: 600, FT: 742,
  hipO: 206, kneeO: 128, kneeI: 30, ankO: 108, ankI: 38, CR: 640, pants: "#2E2B28", skin: "#C08A68", hair: "#2A1D17" });
const HIM = body({ H: 1800, k: 1, nw: 64, sy: 36, S: 222, A: 222, ay: 222, B: 250, RW: 238, RT: 640, RB: 700, CT: 590, CB: 644, FT: 792,
  hipO: 230, kneeO: 150, kneeI: 38, ankO: 128, ankI: 46, CR: 680, pants: "#3A3733", skin: "#8A5A3E", hair: "#16110F" });

// Closed outline, symmetric about x = 0. start sits on the axis; segs trace the right-hand side and end on the axis.
// A seg is [c1x, c1y, c2x, c2y, x, y] (cubic) or [x, y] (straight).
const symPath = (start, segs) => {
  const pts = [start];
  const cs = segs.map((s) => {
    const p = pts[pts.length - 1], c = s.length === 2 ? [p[0], p[1], s[0], s[1], s[0], s[1]] : s;
    pts.push([c[4], c[5]]);
    return c;
  });
  let d = `M${start[0]} ${start[1]}` + cs.map((c) => `C${c.join(" ")}`).join("");
  for (let i = cs.length - 1; i >= 0; i--) { const c = cs[i], p = pts[i]; d += `C${-c[2]} ${c[3]} ${-c[0]} ${c[1]} ${-p[0]} ${p[1]}`; }
  return d + "Z";
};
const both = (s) => `${s}<g transform="scale(-1 1)">${s}</g>`; // right-hand part + its mirror

const torso = (b, front) => symPath([0, front ? 44 : 8], [
  front ? [b.nw * 0.5, 42, b.nw, 16, b.nw, -2] : [b.nw * 0.6, 8, b.nw, 2, b.nw, -4],
  [b.nw + 50, 6, b.S - 44, b.sy - 16, b.S, b.sy],
  [b.A + 6, b.ay],
  [b.A + 10, b.ay + 160, b.B, b.RT - 150, b.B - 4, b.RT - 6],
  [b.RW, b.RT], [b.RW, b.RB],
  [b.RW * 0.6, b.RB + 4, b.RW * 0.3, b.RB + 5, 0, b.RB + 5],
]);
const ribBand = (b) => {
  const n = Math.floor((2 * b.RW - 24) / 22);
  return `<path d="${symPath([0, b.RT - 2], [[b.RW + 1, b.RT - 2], [b.RW, b.RB], [b.RW * 0.6, b.RB + 4, b.RW * 0.3, b.RB + 5, 0, b.RB + 5]])}" fill="${ECRU}" ${LINE}/>
  ${Array.from({ length: n }, (_, i) => { const x = -b.RW + 12 + (i + 1) * ((2 * b.RW - 24) / (n + 1)); return `<line x1="${x.toFixed(1)}" y1="${b.RT + 6}" x2="${x.toFixed(1)}" y2="${b.RB - 2}" ${SEAM}/>`; }).join("")}`;
};
// Right sleeve (viewer's right). Drop shoulder, round deltoid, soft elbow, gathered above the cuff.
const sx = (b, dx) => +(b.S + dx * b.k).toFixed(1);
const sleevePathR = (b) => `M${sx(b, -14)} ${b.sy - 6} C${sx(b, 30)} ${b.sy + 2} ${sx(b, 70)} ${b.sy + 34} ${sx(b, 78)} ${b.sy + 124}
  C${sx(b, 82)} ${b.el - 110} ${sx(b, 92)} ${b.el - 50} ${sx(b, 90)} ${b.el}
  C${sx(b, 88)} ${b.el + 90} ${sx(b, 74)} ${b.CT - 70} ${sx(b, 66)} ${b.CT}
  L${sx(b, -12)} ${b.CT + 6}
  C${sx(b, -12)} ${b.CT - 60} ${sx(b, -8)} ${b.el + 60} ${sx(b, -6)} ${b.el}
  C${sx(b, -6)} ${b.el - 50} ${b.A - 4} ${b.ay + 40} ${b.A - 8} ${b.ay}
  C${b.A - 12} ${b.ay - 80} ${sx(b, -40)} ${b.sy + 40} ${sx(b, -14)} ${b.sy - 6}Z`;
const cuffR = (b) => `<path d="M${sx(b, 66)} ${b.CT} L${sx(b, 58)} ${b.CB} L${sx(b, -6)} ${b.CB + 4} L${sx(b, -12)} ${b.CT + 6} Z" fill="${ECRU}" ${LINE}/>
  ${[0.2, 0.4, 0.6, 0.8].map((t) => `<line x1="${(sx(b, 66) + (sx(b, -12) - sx(b, 66)) * t).toFixed(1)}" y1="${b.CT + 6 * t + 5}" x2="${(sx(b, 58) + (sx(b, -6) - sx(b, 58)) * t).toFixed(1)}" y2="${b.CB + 4 * t - 4}" ${SEAM}/>`).join("")}`;
const sleeveFolds = (b) => `
  <path d="M${sx(b, 6)} ${b.el - 14} q34 14 74 4" ${FOLD}/><path d="M${sx(b, 14)} ${b.el + 18} q28 10 60 2" ${FOLD}/>
  <path d="M${sx(b, 0)} ${b.CT - 34} q36 10 64 0" ${FOLD}/><path d="M${sx(b, 4)} ${b.CT - 16} q30 8 58 -2" ${FOLD}/>`;
const sleeves = (b, shade) => both(`<path d="${sleevePathR(b)}" fill="${ECRU}" ${LINE}/>
  ${shade ? `<path d="${sleevePathR(b)}" fill="url(#shS)"/>${sleeveFolds(b)}` : ""}${cuffR(b)}`);

const handR = (b, back) => {
  const cx = sx(b, 26), w = 34 * b.k, t = b.CB - 6, L = b.FT - b.CB + 6, p = (v) => v.toFixed(1);
  return `<path d="M${p(cx - w)} ${t} C${p(cx - w - 8)} ${p(t + L * 0.35)} ${p(cx - w + 2)} ${p(t + L * 0.8)} ${p(cx - w * 0.45)} ${p(t + L * 0.97)}
    C${p(cx - w * 0.1)} ${p(t + L * 1.03)} ${p(cx + w * 0.5)} ${p(t + L)} ${p(cx + w * 0.78)} ${p(t + L * 0.85)}
    C${p(cx + w + 8)} ${p(t + L * 0.6)} ${p(cx + w + 4)} ${p(t + L * 0.25)} ${p(cx + w - 2)} ${t} Z" fill="${b.skin}"/>
    <path d="M${p(cx - w * 0.5)} ${p(t + L * 0.3)} C${p(cx - w * 0.75)} ${p(t + L * 0.5)} ${p(cx - w * 0.6)} ${p(t + L * 0.68)} ${p(cx - w * 0.2)} ${p(t + L * 0.74)}" fill="none" stroke="#000" stroke-opacity="${back ? 0 : 0.14}" stroke-width="3" stroke-linecap="round"/>`;
};
const legR = (b) => `M-2 ${b.RT - 40} L${b.hipO} ${b.RT - 40} C${b.hipO + 2} ${b.RB + 40} ${b.kneeO + 14} ${b.kn - 120} ${b.kneeO} ${b.kn}
  C${b.kneeO - 6} ${b.kn + 160} ${b.ankO + 4} ${b.AY - 140} ${b.ankO} ${b.AY} L${b.ankI} ${b.AY}
  C${b.ankI - 2} ${b.AY - 160} ${b.kneeI} ${b.kn + 140} ${b.kneeI} ${b.kn}
  C${b.kneeI - 2} ${b.kn - 140} 14 ${b.CR + 60} 4 ${b.CR} L-2 ${b.CR} Z`;
const shoeR = (b) => {
  const x0 = b.ankI - 6, x1 = b.ankO + 8, y = b.AY - 4, F = b.floor;
  return `<path d="M${x0} ${y} L${x1} ${y} C${x1 + 10} ${y + 18} ${x1 + 14} ${F - 16} ${x1 + 8} ${F} L${x0 - 8} ${F} C${x0 - 14} ${F - 18} ${x0 - 8} ${y + 14} ${x0} ${y} Z" fill="${CREAM}" ${LINE}/>
    <path d="M${x0 - 10} ${F - 14} L${x1 + 11} ${F - 14}" ${SEAM}/>`;
};
const lowerBody = (b) => both(`<path d="${legR(b)}" fill="${b.pants}"/>
  <path d="M${(b.kneeO + b.kneeI) / 2 + 6} ${b.kn - 200} L${(b.ankO + b.ankI) / 2 + 4} ${b.AY - 10}" stroke="#000" stroke-opacity="0.18" stroke-width="3" fill="none"/>${shoeR(b)}`);
const sleevePrintOn = (b, side) => {
  const x0 = side * sx(b, 30), y0 = b.sy + 74, x1 = side * sx(b, 26), y1 = b.CT;
  const ang = (Math.atan2(y1 - y0, x1 - x0) * 180) / Math.PI;
  return `<g transform="translate(${x0} ${y0}) rotate(${ang.toFixed(2)}) translate(0 ${-SL_H / 2})">${sleeveArt(0, 0)}</g>`;
};

// FRONT, on her: hood around the neck, long hair over the shoulders, kangaroo pocket, drawcords.
const herFront = (b = HER, shade = false) => {
  const neckFull = `<path d="M-36 -100 L36 -100 C37 -40 42 -14 60 4 L60 60 L-60 60 L-60 4 C-42 -14 -37 -40 -36 -100 Z" fill="${b.skin}"/>`;
  const neckUpper = `<path d="M-36 -100 L36 -100 C37 -50 40 -24 46 -10 L-46 -10 C-40 -24 -37 -50 -36 -100 Z" fill="${b.skin}"/>
    <path d="M-36 -80 C-22 -40 22 -40 36 -80 Z" fill="#000" opacity="0.13"/>`;
  const hoodCollar = `<path d="${symPath([0, -86], [[56, -84, b.nw + 40, -40, b.nw + 30, 26], [b.nw * 0.6, 34, b.nw * 0.3, 40, 0, 40]])}" fill="${ECRU}" ${LINE}/>
    <path d="${symPath([0, -70], [[46, -68, b.nw + 22, -36, b.nw + 14, 16], [b.nw * 0.5, 30, b.nw * 0.2, 34, 0, 34]])}" fill="${ECRU_SHADE}"/>`;
  const top = b.RT - 210, pk = 120 * b.k;
  const pocket = `<path d="M${-pk} ${top} L${pk} ${top} C${pk + 22} ${top + 60} ${b.B - 52} ${b.RT - 70} ${b.B - 30} ${b.RT - 2} L${-b.B + 30} ${b.RT - 2} C${-b.B + 52} ${b.RT - 70} ${-pk - 22} ${top + 60} ${-pk} ${top} Z" fill="none" ${LINE}/>
    <path d="M${pk + 8} ${top + 2} C${pk + 30} ${top + 62} ${b.B - 44} ${b.RT - 70} ${b.B - 24} ${b.RT - 4}" ${SEAM}/>
    <path d="M${-pk - 8} ${top + 2} C${-pk - 30} ${top + 62} ${-b.B + 44} ${b.RT - 70} ${-b.B + 24} ${b.RT - 4}" ${SEAM}/>`;
  const neckline = `<path d="M${-b.nw + 4} 8 C${-b.nw * 0.4} 52 ${b.nw * 0.4} 52 ${b.nw - 4} 8" ${SEAM}/>
    ${[-1, 1].map((s) => `<circle cx="${s * 30}" cy="48" r="4" fill="none" ${LINE}/>
    <path d="M${s * 30} 52 C${s * 32} 110 ${s * 26} 170 ${s * 34} 232" fill="none" stroke="${ECRU_SHADE}" stroke-width="5" stroke-linecap="round"/>
    <path d="M${s * 30} 52 C${s * 32} 110 ${s * 26} 170 ${s * 34} 232" fill="none" stroke="${INK}" stroke-opacity="0.3" stroke-width="1.4"/>
    <rect x="${s * 34 - 3}" y="228" width="6" height="16" rx="2" fill="${ECRU_SHADE}" ${LINE}/>`).join("")}`;
  const hairBack = `<path d="M-84 -184 C-108 -150 -114 -60 -120 40 C-122 82 -102 100 -76 94 C-62 60 -54 0 -48 -60 L48 -60 C54 0 62 60 76 94 C102 100 122 82 120 40 C114 -60 108 -150 84 -200 Z" fill="${b.hair}"/>`;
  const face = `<path d="M0 -58 C42 -58 76 -102 78 -162 C80 -232 46 -284 0 -284 C-46 -284 -80 -232 -78 -162 C-76 -102 -42 -58 0 -58 Z" fill="${b.skin}"/>`;
  const hairFront = `<path d="M-82 -146 C-94 -238 -50 -300 4 -298 C56 -296 94 -240 84 -146 C78 -196 54 -232 20 -244 C-8 -222 -48 -202 -82 -146 Z" fill="${b.hair}"/>
    <path d="M-82 -146 C-88 -100 -84 -60 -78 -30 L-70 -110 Z" fill="${b.hair}"/><path d="M84 -146 C90 -100 86 -60 80 -30 L72 -110 Z" fill="${b.hair}"/>`;
  return `
  ${lowerBody(b)}
  ${neckFull}${hoodCollar}
  <path d="${torso(b, true)}" fill="${ECRU}" ${LINE}/>
  ${shade ? `<path d="${torso(b, true)}" fill="url(#shH)"/><path d="${torso(b, true)}" fill="url(#shV)"/>
    <path d="M${b.A - 12} ${b.ay + 24} q-22 24 -50 32" ${FOLD}/><path d="M${-b.A + 12} ${b.ay + 24} q22 24 50 32" ${FOLD}/>
    <path d="M${-b.RW + 20} ${b.RT - 14} q${b.RW - 20} 12 ${2 * b.RW - 40} 0" ${FOLD}/>` : ""}
  ${pocket}${neckline}${ribBand(b)}
  ${both(handR(b, false))}
  ${sleeves(b, shade)}
  ${chestEmb(112, 168)}
  ${sleevePrintOn(b, 1)}
  ${hairBack}${neckUpper}<g transform="translate(0 16)">${face}${hairFront}</g>`;
};

// BACK, on him: short hair, hood lying flat on the upper back, the seal below it.
const himBack = (b = HIM, shade = false) => {
  const hood = symPath([0, 10], [[30, 10, b.nw + 6, -4, b.nw + 6, -4], [160, 16, 164, 140, 104, 196], [56, 234, 0, 236, 0, 236]]);
  return `
  ${lowerBody(b)}
  <path d="M-48 -130 L48 -130 C49 -60 54 -20 66 2 L-66 2 C-54 -20 -49 -60 -48 -130 Z" fill="${b.skin}"/>
  <g transform="translate(0 20)">
  ${both(`<ellipse cx="80" cy="-176" rx="13" ry="25" fill="${b.skin}"/>`)}
  <path d="M0 -66 C46 -66 84 -110 84 -180 C84 -250 48 -302 0 -302 C-48 -302 -84 -250 -84 -180 C-84 -110 -46 -66 0 -66 Z" fill="${b.skin}"/>
  <path d="M-86 -176 C-92 -262 -48 -308 0 -308 C48 -308 92 -262 86 -176 C86 -130 72 -102 50 -94 C20 -86 -20 -86 -50 -94 C-72 -102 -86 -130 -86 -176 Z" fill="${b.hair}"/>
  </g>
  <path d="${torso(b, false)}" fill="${ECRU}" ${LINE}/>
  ${shade ? `<path d="${torso(b, false)}" fill="url(#shH)"/><path d="${torso(b, false)}" fill="url(#shV)"/>
    <path d="M${-b.RW + 20} ${b.RT - 14} q${b.RW - 20} 12 ${2 * b.RW - 40} 0" ${FOLD}/>` : ""}
  ${ribBand(b)}
  <path d="${hood}" fill="${ECRU}" ${LINE}/><line x1="0" y1="18" x2="0" y2="242" ${SEAM}/>
  ${shade ? `<path d="${hood}" fill="url(#shH)"/><path d="M-96 212 C-52 246 52 246 96 212" ${FOLD}/>` : ""}
  ${both(handR(b, true))}
  ${sleeves(b, shade)}
  ${backPrint(-BP_W / 2, 260)}
  ${sleevePrintOn(b, -1)}`;
};
// Shared gradients for the figures (garment shading only, never over the prints).
const FIG_DEFS = `
    <linearGradient id="shH" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="${INK}" stop-opacity="0.13"/><stop offset="0.22" stop-color="${INK}" stop-opacity="0"/>
      <stop offset="0.78" stop-color="${INK}" stop-opacity="0"/><stop offset="1" stop-color="${INK}" stop-opacity="0.13"/></linearGradient>
    <linearGradient id="shV" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#FFFFFF" stop-opacity="0.18"/><stop offset="0.45" stop-color="#FFFFFF" stop-opacity="0"/>
      <stop offset="1" stop-color="${INK}" stop-opacity="0.07"/></linearGradient>
    <linearGradient id="shS" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="${INK}" stop-opacity="0.06"/><stop offset="0.5" stop-color="${INK}" stop-opacity="0"/>
      <stop offset="1" stop-color="${INK}" stop-opacity="0.14"/></linearGradient>`;

// ---------- standalone production art ----------
writeFileSync(OUT + "A02_hoodie_back_print.svg", svg(BP_W, BP_H, `<rect width="${BP_W}" height="${BP_H}" fill="${ECRU}"/>${backPrint(0, 0)}`, "A02 Hoodie — back print, 280 x 360 mm, 2 inks (1 unit = 1 mm)"));
writeFileSync(OUT + "A02_hoodie_sleeve_print.svg", svg(SL_W, SL_H, `<rect width="${SL_W}" height="${SL_H}" fill="${ECRU}"/>${sleeveArt(0, 0)}`, "A02 Hoodie — left sleeve print, 320 x 30 mm, 1 ink (1 unit = 1 mm)"));
writeFileSync(OUT + "A02_hoodie_chest_embroidery.svg", svg(EMB_W, EMB_H, chestEmb(EMB_W / 2, EMB_H / 2), "A02 Hoodie — left chest embroidery, 80 x 28 mm, Terac Blue thread (1 unit = 1 mm)"));

// ---------- A02 presentation board (matches A04 layout) ----------
const W = 2300, H = 1500;
const K = 0.6; // flats: px per mm
const FX = 430, BX = 1110, GY = 520; // neck-centre of the two flats on the board
const P = (x, y) => [FX + x * K, GY + y * K]; // front-flat mm -> board px
const Q = (x, y) => [BX + x * K, GY + y * K]; // back-flat mm -> board px
const KP = 0.31, BFLOOR = 900; // full figures on the board: px per mm + floor line

// sleeve print anchor on the front flat (for the callout)
const sa = sleeveAxis(1, 130, 80 + SL_W / 2);
const [slx, sly] = P(sa.px, sa.py);

const card = (x, y, w, h, title, lines, art) => `
  <g transform="translate(${x} ${y})">
    <rect width="${w}" height="${h}" rx="10" fill="${CREAM}"/>
    ${txt(24, 38, title, { size: 14, fill: INK, weight: 700, anchor: "start", ls: 3 })}
    ${lines.map((l, i) => txt(24, 72 + i * 26, l, { size: 15, fill: INK, weight: 500, anchor: "start" })).join("")}
    ${art || ""}
  </g>`;

const board = `
  <rect width="${W}" height="${H}" fill="${BG}"/>
  ${mark(116, 112, 46, BLUE)}
  ${txt(156, 128, "Terac Drop 01 — CLAIMED", { size: 34, fill: INK, weight: 700, anchor: "start", ls: -0.5 })}
  ${txt(W - 100, 128, "A02 · Hoodie", { size: 22, fill: INK, weight: 500, anchor: "end" })}
  ${txt(100, 196, "The hoodie is the certificate you wear: CLAIMED on your chest, the seal on your back, your serial down your sleeve.", { size: 20, fill: INK, weight: 500, anchor: "start" })}

  ${txt(100, 300, "STUDIO · FRONT", { size: 16, fill: INK, weight: 700, anchor: "start", ls: 3 })}
  ${txt(690, 300, "STUDIO · BACK", { size: 16, fill: INK, weight: 700, anchor: "start", ls: 3 })}
  ${txt(1440, 300, "STUDIO · ON BODY & DETAILS", { size: 16, fill: INK, weight: 700, anchor: "start", ls: 3 })}
  <defs>
    ${FIG_DEFS}
    <clipPath id="sf"><rect x="100" y="330" width="540" height="700" rx="14"/></clipPath>
    <clipPath id="sb"><rect x="690" y="330" width="540" height="700" rx="14"/></clipPath>
    <clipPath id="ob"><rect x="1440" y="330" width="760" height="440" rx="14"/></clipPath>
    <clipPath id="de"><rect x="1440" y="806" width="480" height="270" rx="12"/></clipPath>
    <clipPath id="sl"><rect x="1940" y="806" width="260" height="270" rx="12"/></clipPath>
  </defs>
  <image href="${embedJpg("A02_3d_hoodie_front.png", 1000)}" x="100" y="330" width="540" height="700" preserveAspectRatio="xMidYMid slice" clip-path="url(#sf)"/>
  ${dim(100, 1064, 640, 1064, "600 mm chest (size L) · left chest 80 × 28 mm · left sleeve 320 × 30 mm")}
  <image href="${embedJpg("A02_3d_hoodie_back.png", 1000)}" x="690" y="330" width="540" height="700" preserveAspectRatio="xMidYMid slice" clip-path="url(#sb)"/>
  ${dim(1260, 420, 1260, 920, "280 × 360 mm · 260 mm below collar", true)}
  <image href="${embedJpg("A02_studio_on_body.png", 1200)}" x="1440" y="330" width="760" height="440" preserveAspectRatio="xMidYMid slice" clip-path="url(#ob)"/>
  ${txt(1440, 792, "FULL-LENGTH · CHEST EMBROIDERY STUDY (80 × 28 MM) & BACK SEAL", { size: 12, fill: INK, weight: 700, anchor: "start", ls: 2.0 })}
  <image href="${embedJpg("A02_embroidery_detail.png", 1000)}" x="1440" y="806" width="480" height="270" preserveAspectRatio="xMidYMid slice" clip-path="url(#de)"/>
  <image href="${embedJpg("A02_3d_hoodie_back.png", 900)}" x="1840" y="690" width="460" height="620" preserveAspectRatio="xMidYMid slice" clip-path="url(#sl)"/>

  ${card(100, 1110, 560, 240, "FRONT · LEFT CHEST", [
    "Flat embroidery, Terac Blue thread",
    "CLAIMED stamp lockup 80 × 28 mm (≥ 50 mm rule)",
    "180 mm below shoulder, 130 mm off centre",
  ], `<g transform="translate(280 192) scale(2.4)">${chestEmb(0, 0)}</g>`)}
  ${card(690, 1110, 760, 240, "SLEEVE · LEFT", [
    "Screen print, 1 ink: Terac Blue (Pantone Blue 072 C)",
    "320 × 30 mm, starts 80 mm below shoulder seam",
    "Reads shoulder → cuff. Every piece numbered.",
  ], `<g transform="translate(24 172) scale(2.25)">${sleeveArt(0, 0)}</g>`)}
  ${card(1480, 1110, 720, 240, "HOODIE SPEC", [
    "Ecru 400 gsm brushed fleece, boxy fit, sizes XS–XXL",
    "Back: screen print 280 × 360 mm, 2 spot inks:",
    "Terac Blue (Pantone Blue 072 C) + Ink; ecru = no ink",
    "Seal knocks out to garment, mark never on low contrast",
    "Inside neck tape: “Everyone is an expert in something.”",
  ])}
  ${txt(100, H - 70, "Every piece follows the brand kit: Terac Blue #0A06F7 exact, official mark unaltered, Geist only, max 3 inks.", { size: 15, fill: INK, weight: 500, anchor: "start" })}`;
writeFileSync(OUT + "A02_board_hoodie.svg", svg(W, H, board, "A02 Hoodie — CLAIMED"));
console.log("A02 written");

// ---------- A02 on-person mockup (matches the A04 mockup: 2000 x 1400 studio scene, noise, label bottom right) ----------
// Fabric shading and figure shadows sit on the garment and the wall only; prints and the mark stay flat.
{
  const MW = 2000, MH = 1400, MK = 0.68, FLOOR = 1300; // full-length figures, both standing on one floor line
  const detail = (x, y, w, h, title, sub, art) => `
    <g transform="translate(${x} ${y})" filter="url(#lift)">
      <rect width="${w}" height="${h}" rx="10" fill="${CREAM}"/>
    </g>
    <g transform="translate(${x} ${y})">
      <rect x="18" y="18" width="${w - 36}" height="${h - 92}" rx="6" fill="${ECRU}"/>
      <rect x="18" y="18" width="${w - 36}" height="${h - 92}" rx="6" fill="url(#weave)" opacity="0.5"/>
      ${art}
      ${txt(20, h - 44, title, { size: 17, fill: INK, weight: 700, anchor: "start" })}
      ${txt(20, h - 20, sub, { size: 14, fill: INK, weight: 500, anchor: "start" })}
    </g>`;
  const scene = `
  <defs>
    <linearGradient id="wall" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#d8d4cb"/><stop offset="1" stop-color="#c9c4b9"/></linearGradient>
    ${FIG_DEFS}
    <linearGradient id="floor" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#bdb7ab"/><stop offset="1" stop-color="#cbc6bb"/></linearGradient>
    <filter id="soft" x="-50%" y="-200%" width="200%" height="500%"><feGaussianBlur stdDeviation="10"/></filter>
    <filter id="fig" x="-20%" y="-10%" width="140%" height="130%"><feDropShadow dx="14" dy="18" stdDeviation="16" flood-color="#000" flood-opacity="0.16"/></filter>
    <filter id="lift" x="-10%" y="-10%" width="120%" height="130%"><feDropShadow dx="0" dy="14" stdDeviation="12" flood-color="#000" flood-opacity="0.2"/></filter>
    <pattern id="weave" width="3" height="3" patternUnits="userSpaceOnUse"><rect width="3" height="1" fill="#000" opacity="0.05"/><rect width="1" height="3" fill="#000" opacity="0.05"/></pattern>
    <filter id="noise"><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="3" stitchTiles="stitch"/><feColorMatrix values="0 0 0 0 .5  0 0 0 0 .5  0 0 0 0 .5  0 0 0 .55 0"/></filter>
  </defs>
  <rect width="${MW}" height="${MH}" fill="url(#wall)"/>
  <rect y="${FLOOR - 40}" width="${MW}" height="${MH - FLOOR + 40}" fill="url(#floor)"/>
  ${[[430, HER], [1050, HIM]].map(([x, b]) => `<ellipse cx="${x}" cy="${FLOOR + 2}" rx="${(b.ankO + 60) * MK * 1.6}" ry="16" fill="#000" opacity="0.22" filter="url(#soft)"/>`).join("")}
  <g transform="translate(430 ${FLOOR - HER.floor * MK}) scale(${MK})" filter="url(#fig)">${herFront(HER, true)}</g>
  <g transform="translate(1050 ${FLOOR - HIM.floor * MK}) scale(${MK})" filter="url(#fig)">${himBack(HIM, true)}</g>
  ${detail(1500, 250, 440, 330, "Left chest · embroidery", "CLAIMED lockup 80 × 28 mm · Terac Blue thread",
    `<g transform="translate(220 145) scale(3.6)">${chestEmb(0, 0)}</g>`)}
  ${detail(1500, 630, 440, 330, "Left sleeve · print", "320 × 30 mm · 1 ink · Terac Blue 072 C",
    `<g transform="translate(36 150) scale(1.15)">${sleeveArt(0, 0)}</g>`)}
  <rect width="${MW}" height="${MH}" filter="url(#noise)" opacity="0.35" style="mix-blend-mode:multiply"/>
  ${txt(MW - 60, MH - 80, "A02 · Hoodie, worn: front on her, back on him", { size: 26, fill: INK, weight: 700, anchor: "end", ls: -0.3 })}
  <g opacity="0.75">${txt(MW - 60, MH - 46, "Ecru 400 gsm fleece · CLAIMED chest embroidery · 2-ink back seal · serial down the left sleeve", { size: 18, fill: INK, weight: 500, anchor: "end" })}</g>`;
  writeFileSync(OUT + "A02_mockup_on-person.svg", svg(MW, MH, scene, "A02 Hoodie — on a person (mockup)"));
  console.log("A02 mockup written");
}
