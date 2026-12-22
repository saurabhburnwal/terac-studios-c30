// Local-only helper: serves /home/krypton/MCA/Hackathon/Terac and lets the brand generator page save SVG/PNG files into brand/out/.
import { createServer } from "node:http";
import { readFile, writeFile, mkdir } from "node:fs/promises";
import { extname, join, normalize, basename } from "node:path";

const ROOT = "/home/krypton/MCA/Hackathon/Terac";
const OUT = join(ROOT, "brand/out");
const TYPES = { ".html": "text/html", ".svg": "image/svg+xml", ".js": "text/javascript", ".mjs": "text/javascript", ".png": "image/png", ".mp4": "video/mp4", ".json": "application/json", ".css": "text/css" };
await mkdir(OUT, { recursive: true });

createServer(async (req, res) => {
  const url = new URL(req.url, "http://127.0.0.1");
  if (req.method === "POST" && url.pathname === "/save") {
    const name = basename(url.searchParams.get("name") || "");
    if (!/^[\w.-]+\.(svg|png)$/.test(name)) { res.writeHead(400).end("bad name"); return; }
    const chunks = []; for await (const c of req) chunks.push(c);
    let buf = Buffer.concat(chunks);
    if (name.endsWith(".png")) buf = Buffer.from(buf.toString().replace(/^data:image\/png;base64,/, ""), "base64");
    await writeFile(join(OUT, name), buf); res.writeHead(200).end("saved " + name); return;
  }
  const p = normalize(join(ROOT, decodeURIComponent(url.pathname)));
  if (!p.startsWith(ROOT)) { res.writeHead(403).end(); return; }
  try { const data = await readFile(p); res.writeHead(200, { "content-type": TYPES[extname(p)] || "application/octet-stream", "cache-control": "no-store" }).end(data); }
  catch { res.writeHead(404).end("not found"); }
}).listen(8766, "127.0.0.1", () => console.log("save-server on http://127.0.0.1:8766"));
