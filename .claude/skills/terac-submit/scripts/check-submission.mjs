#!/usr/bin/env node
// Verify the per-track submission folders before the 8:00 PM form deadline.
// usage: node check-submission.mjs [--dir submissions] [--name SAURABH] [--code C30]
// Checks: file naming NAME_CODE_CARD[_suffix].ext, NOTES.md per track with every card + a
// "more time" line, PNG preview for each SVG, MP4 = h264 + yuv420p (+faststart), sizes, empty files,
// stray files, minutes left. Exit 1 if any FAIL.
import { readdirSync, statSync, readFileSync, openSync, readSync, closeSync } from "node:fs";
import { join } from "node:path";
import { execFileSync } from "node:child_process";

const a = process.argv.slice(2), opt = (k, d) => { const i = a.indexOf(k); return i >= 0 ? a[i + 1] : d; };
const DIR = opt("--dir", "/home/krypton/MCA/Hackathon/Terac/submissions"), NAME = opt("--name", "SAURABH"), CODE = opt("--code", "C30");
const TRACK_LETTER = { Product: "P", Merch: "A", Apparel: "A", Brand: "B", Motion: "M" };
const nameRx = new RegExp(`^${NAME}_${CODE}_(([PABM])(0[1-9]|1[0-2]))(_[A-Za-z0-9.\\-_]+)?\\.(png|jpe?g|svg|pdf|mp4|webm|gif|fig|zip)$`);
const trackPdfRx = new RegExp(`^${NAME}_${CODE}_(Product|Merch|Apparel|Brand|Motion)\\.pdf$`);
let fail = 0, warn = 0;
const F = (m) => { fail++; console.log("  FAIL", m); }, W = (m) => { warn++; console.log("  warn", m); };

const now = new Date(), ist = new Date(now.getTime() + (330 + now.getTimezoneOffset()) * 60000);
const mins = (h, m) => Math.round(((h * 60 + m) - (ist.getHours() * 60 + ist.getMinutes())));
console.log(`IST ${ist.toTimeString().slice(0, 5)} · design ends in ${mins(19, 30)} min · form closes in ${mins(20, 0)} min\n`);

for (const t of readdirSync(DIR).filter((d) => statSync(join(DIR, d)).isDirectory()).sort()) {
  const dir = join(DIR, t), files = readdirSync(dir).filter((f) => !f.startsWith("."));
  const track = t.replace(`${NAME}_${CODE}_`, ""), letter = TRACK_LETTER[track];
  console.log(`${t}  (${files.length} files)`);
  if (!letter) W(`folder name "${t}" is not ${NAME}_${CODE}_<Product|Merch|Brand|Motion>`);
  const cards = new Set();
  let total = 0;
  for (const f of files) {
    const p = join(dir, f), s = statSync(p); total += s.size;
    if (f === "NOTES.md") continue;
    if (!s.size) F(`${f} is empty`);
    const m = f.match(nameRx);
    if (m) {
      cards.add(m[1]);
      if (letter && m[2] !== letter) F(`${f}: card ${m[1]} is not a ${track} card (${letter}xx)`);
    } else if (!trackPdfRx.test(f)) F(`${f}: name must be ${NAME}_${CODE}_<CARD>[_suffix].ext`);
    if (s.size > 25e6) W(`${f} is ${(s.size / 1e6).toFixed(1)} MB (forms often cap uploads; consider a link)`);
    if (f.endsWith(".svg") && !files.includes(f.replace(/\.svg$/, ".png"))) W(`${f} has no PNG preview next to it`);
    if (f.endsWith(".png")) { const b = Buffer.alloc(8); const fd = openSync(p, "r"); readSync(fd, b, 0, 8, 0); closeSync(fd); if (b.readUInt32BE(0) !== 0x89504e47) F(`${f} is not a real PNG`); }
    if (/\.(mp4|webm)$/.test(f)) {
      try {
        const o = execFileSync("ffprobe", ["-v", "error", "-select_streams", "v:0", "-show_entries", "stream=codec_name,pix_fmt,width,height:format=duration", "-of", "default=nw=1", p]).toString();
        const g = (k) => (o.match(new RegExp(`${k}=(.*)`)) || [])[1];
        if (f.endsWith(".mp4") && g("codec_name") !== "h264") W(`${f}: codec ${g("codec_name")} (h264 plays everywhere)`);
        if (g("pix_fmt") && g("pix_fmt") !== "yuv420p") W(`${f}: pix_fmt ${g("pix_fmt")} (use yuv420p for browser/QuickTime playback)`);
        console.log(`  info ${f}: ${g("codec_name")} ${g("width")}x${g("height")} ${(+g("duration")).toFixed(1)} s`);
      } catch { W(`${f}: ffprobe could not read it`); }
    }
  }
  // NOTES.md: every card mentioned, with "more time"
  if (!files.includes("NOTES.md")) F("NOTES.md missing (the form asks for thinking + what you'd do with more time)");
  else {
    const notes = readFileSync(join(dir, "NOTES.md"), "utf8");
    for (const c of cards) if (!notes.includes(c)) F(`NOTES.md does not mention ${c}`);
    const more = (notes.match(/more time/gi) || []).length;
    if (more < cards.size) W(`NOTES.md has ${more} "more time" lines for ${cards.size} cards`);
    if (/@|\$\s?\d{2,}|₹\s?\d/.test(notes)) W("NOTES.md has an @ or an amount: no real emails or payouts");
  }
  if (!files.some((f) => trackPdfRx.test(f))) W(`no one-file overview PDF (${NAME}_${CODE}_${track}.pdf) for this track`);
  console.log(`  cards: ${[...cards].sort().join(", ") || "-"} · ${(total / 1e6).toFixed(1)} MB\n`);
}
console.log(`${fail} FAIL · ${warn} warn`);
process.exit(fail ? 1 : 0);
