// Local-only MP4 frame exporter for motion/index.html.
// Usage: node server.mjs  -> then open http://127.0.0.1:8791/motion/export/export.html in Chrome (headless works).
// Frames land in motion/export/frames/; encode with ffmpeg (see encode.sh).
import { createServer } from "node:http";
import { readFile, writeFile, mkdir } from "node:fs/promises";
import { join, normalize, extname } from "node:path";
const ROOT = "/home/krypton/MCA/Hackathon/Terac", FR = join(ROOT, "motion/export/frames");
await mkdir(FR, { recursive: true });
const T = { ".html": "text/html", ".svg": "image/svg+xml", ".mp4": "video/mp4" };
createServer(async (req, res) => {
  const u = new URL(req.url, "http://x");
  if (req.method === "POST" && u.pathname === "/frame") {
    const c = []; for await (const b of req) c.push(b);
    await writeFile(join(FR, `f${String(+u.searchParams.get("i")).padStart(4, "0")}.png`), Buffer.concat(c));
    return res.end("ok");
  }
  if (u.pathname === "/done") { res.end("ok"); console.log("DONE"); setTimeout(() => process.exit(0), 200); return; }
  const p = normalize(join(ROOT, decodeURIComponent(u.pathname)));
  if (!p.startsWith(ROOT)) return res.writeHead(403).end();
  let d; try { d = await readFile(p); } catch { return res.writeHead(404).end(); }
  res.writeHead(200, { "content-type": T[extname(p)] || "application/octet-stream" }).end(d);
}).listen(8791, "127.0.0.1", () => console.log("up"));
