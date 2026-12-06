#!/usr/bin/env node
// Gemini image generation / editing over REST (no npm install needed; Node 18+).
// Key: env GEMINI_API_KEY, else the first line of ~/.config/gemini/api_key (chmod 600).
//
// usage:
//   node gemini-image.mjs --prompt "..." --out base.png [--image ref.png ...] [--aspect 4:5] [--size 2K]
//                         [--model gemini-nano-banana-2.1] [--text]
//   node gemini-image.mjs --list            # list models that can output images
// Notes:
//   --image can repeat (reference photos, a blank garment to edit, a style ref).
//   --aspect: 1:1 3:4 4:3 4:5 5:4 9:16 16:9 21:9 ; --size: 1K 2K 4K
//   If you get 404 for the model, run --list and pass one of the listed names with --model.
import { readFileSync, writeFileSync, existsSync } from "node:fs";
import { homedir } from "node:os";
import { extname } from "node:path";

const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : d; };
const all = (k) => args.flatMap((a, i) => (a === k ? [args[i + 1]] : []));
const has = (k) => args.includes(k);

let key = process.env.GEMINI_API_KEY || process.env.GOOGLE_API_KEY;
const keyFile = `${homedir()}/.config/gemini/api_key`;
if (!key && existsSync(keyFile)) key = readFileSync(keyFile, "utf8").split("\n")[0].trim();
if (!key) {
  console.error(`No API key. Set GEMINI_API_KEY in the environment Claude Code starts from, or put the key in ${keyFile} (chmod 600). Never paste it into the chat.`);
  process.exit(2);
}
const BASE = "https://generativelanguage.googleapis.com";
const H = { "x-goog-api-key": key, "Content-Type": "application/json" };

if (has("--list")) {
  const r = await fetch(`${BASE}/v1beta/models?pageSize=200`, { headers: H });
  const j = await r.json();
  if (!r.ok) { console.error(r.status, JSON.stringify(j.error || j)); process.exit(1); }
  for (const m of j.models || []) if (/image|banana/i.test(m.name)) console.log(m.name.replace("models/", ""), "-", m.displayName || "");
  process.exit(0);
}

const prompt = opt("--prompt"); const out = opt("--out", "gemini.png");
if (!prompt) { console.error("--prompt is required"); process.exit(2); }
const model = opt("--model", "gemini-nano-banana-2.1");
const mime = (p) => ({ ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp" })[extname(p).toLowerCase()] || "image/png";
const parts = [{ text: prompt }, ...all("--image").map((p) => ({ inline_data: { mime_type: mime(p), data: readFileSync(p).toString("base64") } }))];
const imageConfig = { aspectRatio: opt("--aspect", "4:5") };
if (opt("--size")) imageConfig.imageSize = opt("--size");
const body = { contents: [{ parts }], generationConfig: { responseModalities: has("--text") ? ["TEXT", "IMAGE"] : ["IMAGE"], imageConfig } };

const t0 = Date.now();
const r = await fetch(`${BASE}/v1/models/${model}:generateContent`, { method: "POST", headers: H, body: JSON.stringify(body) });
const j = await r.json();
if (!r.ok) { console.error(`HTTP ${r.status}:`, JSON.stringify(j.error || j).slice(0, 800)); process.exit(1); }
let n = 0;
for (const c of j.candidates || []) for (const p of c.content?.parts || []) {
  const d = p.inlineData || p.inline_data;
  if (d?.data) {
    const f = n ? out.replace(/(\.\w+)?$/, `_${n}$1`) : out;
    writeFileSync(f, Buffer.from(d.data, "base64")); console.log("wrote", f); n++;
  } else if (p.text) console.log("text:", p.text);
}
if (!n) { console.error("no image returned:", JSON.stringify(j).slice(0, 800)); process.exit(1); }
console.log(`${model} · ${((Date.now() - t0) / 1000).toFixed(1)} s`);
