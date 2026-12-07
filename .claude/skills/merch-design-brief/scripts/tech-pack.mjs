#!/usr/bin/env node
// Build a vendor-ready merch tech pack (A4 landscape HTML -> PDF) from a JSON spec.
// usage: node tech-pack.mjs <spec.json> <out.html>
//        then: headless-render/scripts/render.sh out.html out.pdf 1123 794
// Paths inside the spec are relative to the spec file. Pages:
//   1 Overview: item, concept, garment spec, colour standards, views
//   2..n One page per placement: exact artwork, size, position, method, colours, notes
//   last Production: size run + print grading, labels & packaging, QC checklist, approval steps
import { readFileSync, writeFileSync } from "node:fs";
import { resolve, dirname } from "node:path";

const [specPath, outPath] = process.argv.slice(2);
if (!specPath || !outPath) { console.error("usage: tech-pack.mjs <spec.json> <out.html>"); process.exit(2); }
const S = JSON.parse(readFileSync(specPath, "utf8"));
const base = dirname(resolve(specPath));
const url = (p) => (p ? "file://" + resolve(base, p) : "");
const e = (t = "") => String(t).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
const MARK_D = (() => { try { return readFileSync(resolve(base, S.logo || "../../../../merch/brand/logo.svg"), "utf8").match(/ d="([^"]+)"/)[1]; } catch { return ""; } })();
const mark = (h, fill = "#0A06F7") => MARK_D ? `<svg width="${h * 139 / 146}" height="${h}" viewBox="0 0 139 146"><path fill-rule="evenodd" fill="${fill}" d="${MARK_D}"/></svg>` : "";
const rows = (o) => Object.entries(o || {}).map(([k, v]) => `<tr><th>${e(k)}</th><td>${e(Array.isArray(v) ? v.join(" · ") : v)}</td></tr>`).join("");
const list = (a) => `<ul>${(a || []).map((x) => `<li>${e(x)}</li>`).join("")}</ul>`;
const pages = [];
let n = 0;
const page = (title, body) => {
  n++;
  pages.push(`<section class="page">
  <header>${mark(22)}<b>${e(S.drop || "")}</b><span>${e(S.code)} · ${e(S.item)} · Tech pack</span><span class="pg">${e(title)} · p${n}</span></header>
  ${body}
  <footer>${e(S.owner || "")} · ${e(S.version || "v1")} · ${e(S.date || "")} · Colours are Pantone Solid Coated standards; hex values are for screen only. Supplier must submit a physical strike-off before bulk.</footer>
</section>`);
};

// 1. Overview
const colours = (S.colours || []).map((c) => `<tr><td><i style="background:${e(c.hex)}"></i></td><td><b>${e(c.name)}</b></td><td>${e(c.pantone || "")}</td><td>${e(c.hex || "")}</td><td>${e(c.type || "")}</td><td>${e(c.use || "")}</td></tr>`).join("");
page("Overview", `
  <div class="cols">
    <div class="col">
      <h1>${e(S.item)}</h1><p class="lede">${e(S.concept || "")}</p>
      <h3>Garment / base</h3><table class="kv">${rows(S.garment)}</table>
      <h3>Colour standards</h3>
      <table class="cl"><tr><th></th><th>Colour</th><th>Pantone</th><th>Hex (screen)</th><th>Type</th><th>Used for</th></tr>${colours}</table>
      ${S.inkCount ? `<p class="note">Max ${e(S.inkCount)} spot colours per print. ${e(S.inkNote || "")}</p>` : ""}
    </div>
    <div class="col views">${(S.views || []).map((v) => `<figure><img src="${url(v.img)}"><figcaption>${e(v.label)}</figcaption></figure>`).join("")}</div>
  </div>`);

// 2. Placements
for (const p of S.placements || []) {
  page(p.name, `
  <div class="cols">
    <div class="col art"><div class="artbox" style="background:${e(p.ground || S.garment?.["Colour ref"] || "#ECE5D3")}"><img src="${url(p.art)}"></div>
      <p class="cap">${p.caption ? e(p.caption) : `Artwork at true proportion. Vector master: ${e(p.art?.split("/").pop() || "")}`}</p></div>
    <div class="col">
      <h1>${e(p.name)}</h1>
      <table class="kv">${rows({ Method: p.method, "Finished size": p.size, Position: p.position, Colours: p.colours, ...(p.extra || {}) })}</table>
      ${p.diagram ? `<figure class="diag"><img src="${url(p.diagram)}"></figure>` : ""}
      ${p.notes?.length ? `<h3>Production notes</h3>${list(p.notes)}` : ""}
    </div>
  </div>`);
}

// 3. Production
const run = S.sizeRun ? `<table class="cl"><tr><th>Size</th>${S.sizeRun.map((s) => `<th>${e(s.size)}</th>`).join("")}</tr>
  ${Object.keys(S.sizeRun[0]).filter((k) => k !== "size").map((k) => `<tr><td><b>${e(k)}</b></td>${S.sizeRun.map((s) => `<td>${e(s[k])}</td>`).join("")}</tr>`).join("")}</table>` : "";
page("Production", `
  <div class="cols">
    <div class="col">${run ? `<h3>Size run and print grading</h3>${run}` : ""}
      <h3>Labels, trims and packaging</h3>${list(S.packaging)}
      ${S.quantities ? `<h3>Quantities</h3><p>${e(S.quantities)}</p>` : ""}</div>
    <div class="col"><h3>Quality control</h3>${list(S.qc)}
      <h3>Approval steps</h3>${list(S.approvals || ["Digital proof signed off (this pack)", "Physical strike-off / sew-out on the actual garment colour, checked against Pantone Blue 072 C under D65 light", "Pre-production sample in size M", "Bulk: 1 random unit per 50 checked against the approved sample"])}</div>
  </div>`);

writeFileSync(outPath, `<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<style>
@page{size:297mm 210mm;margin:0}
*{box-sizing:border-box}body{margin:0;font-family:Geist,Inter,Helvetica,Arial,sans-serif;color:#111;-webkit-print-color-adjust:exact;print-color-adjust:exact}
.page{width:297mm;height:210mm;padding:12mm 14mm 10mm;display:flex;flex-direction:column;page-break-after:always;background:#F7F6F2;position:relative}
header{display:flex;align-items:center;gap:3mm;font-size:9pt;border-bottom:.4mm solid #111;padding-bottom:3mm;margin-bottom:6mm}
header b,header span{white-space:nowrap}header span:not(.pg){overflow:hidden;text-overflow:ellipsis;min-width:0}header b{font-size:11pt}header span{opacity:.75}header .pg{margin-left:auto;text-transform:uppercase;letter-spacing:.15em;font-weight:700;font-size:8pt;opacity:1}
footer{margin-top:auto;font-size:7pt;opacity:.6;padding-top:3mm;border-top:.2mm solid #11111140}
.cols{display:flex;gap:10mm;flex:1;min-height:0}.col{flex:1;min-width:0;display:flex;flex-direction:column}
h1{font-size:22pt;margin:0 0 2mm;letter-spacing:-.02em}h3{font-size:8pt;letter-spacing:.18em;text-transform:uppercase;margin:5mm 0 2mm}
.lede{font-size:10.5pt;line-height:1.4;margin:0 0 2mm}
table{border-collapse:collapse;width:100%;font-size:8.5pt}td,th{text-align:left;padding:1.3mm 2mm;border-bottom:.2mm solid #11111226;vertical-align:top}
.kv th{width:32%;font-weight:600}.cl th{font-weight:700;font-size:7.5pt}
.cl i{display:inline-block;width:8mm;height:6mm;border-radius:1mm;border:.2mm solid #11111140}
.note{font-size:8pt;margin-top:2mm}ul{margin:0;padding-left:4.5mm;font-size:8.5pt;line-height:1.45}
.views{display:grid;grid-template-columns:1fr 1fr;gap:4mm;align-content:start}.views figure{margin:0}
.views img{width:100%;height:58mm;object-fit:contain;background:#E7E6E1;border-radius:2mm}
figcaption,.cap{font-size:7.5pt;opacity:.7;margin-top:1mm}
.artbox{flex:1;border-radius:2mm;display:flex;align-items:center;justify-content:center;padding:10mm;min-height:0}
.artbox img{width:100%;height:100%;max-height:120mm;object-fit:contain}.diag img{width:100%;max-height:60mm;object-fit:contain;background:#E7E6E1;border-radius:2mm}.diag{margin:4mm 0 0}
</style></head><body>${pages.join("\n")}</body></html>`);
console.log(`wrote ${outPath} · ${n} pages · render: render.sh ${outPath} out.pdf 1123 794`);
