// BHUGOL HyperFrames page -> silent MP4 on a Windows laptop GPU (Chrome + ANGLE/D3D11). 6 Dec 2026, Great Pyramid Short.
// Usage: node render_win.mjs <pageDir> <outMp4> <dur> <workers> <chromeExe> <ffmpegExe> <stillsDir>
import puppeteer from "puppeteer-core";
import { spawn } from "node:child_process";
import http from "node:http";
import fs from "node:fs";
import path from "node:path";

const [pageDir, outMp4, durS, workersS, chrome, ff, stillsDir] = process.argv.slice(2);
const FPS = 30, N = Math.round(+durS * FPS), K = +workersS;
fs.mkdirSync(stillsDir, { recursive: true });
const MIME = { ".html": "text/html", ".js": "text/javascript", ".json": "application/json", ".png": "image/png", ".jpg": "image/jpeg",
  ".woff2": "font/woff2", ".ttf": "font/ttf", ".svg": "image/svg+xml", ".css": "text/css" };
const srv = http.createServer((q, r) => { const f = path.join(pageDir, decodeURIComponent(q.url.split("?")[0]).replace(/^\/+/, "") || "index.html");
  fs.readFile(f, (e, d) => { if (e) { r.writeHead(404); r.end(); return; } r.writeHead(200, { "Content-Type": MIME[path.extname(f)] || "application/octet-stream" }); r.end(d); }); });
await new Promise(r => srv.listen(8765, "127.0.0.1", r));

const GPU_ARGS = ["--ignore-gpu-blocklist", "--enable-gpu", "--enable-gpu-rasterization", "--use-angle=d3d11", "--force_high_performance_gpu",
  "--max-active-webgl-contexts=32", "--disable-background-timer-throttling", "--disable-renderer-backgrounding", "--disable-backgrounding-occluded-windows"];
async function openPage(tag) {
  for (const headless of [true, false]) {
    const b = await puppeteer.launch({ executablePath: chrome, headless, protocolTimeout: 600000, defaultViewport: null,
      args: [...GPU_ARGS, ...(headless ? [] : ["--window-position=-3000,0", "--window-size=600,400"])] });
    const p = await b.newPage(); await p.setViewport({ width: 1080, height: 1920 });
    p.on("pageerror", e => console.log("PAGEERR", tag, e.message));
    const gl = await p.evaluate(() => { const c = document.createElement("canvas"); const g = c.getContext("webgl2") || c.getContext("webgl");
      const e = g && g.getExtension("WEBGL_debug_renderer_info"); return g ? (e ? g.getParameter(e.UNMASKED_RENDERER_WEBGL) : g.getParameter(g.RENDERER)) : "NO WEBGL"; });
    console.log("GLRENDERER", tag, headless ? "headless" : "window", gl);
    if (!/swiftshader|llvmpipe|software|basic render|NO WEBGL/i.test(gl)) return { b, p, gl };
    await b.close();
  }
  throw new Error("no hardware WebGL in Chrome");
}
async function worker(i, f0, f1) {
  const tag = "w" + i; const { b, p, gl } = await openPage(tag);
  await p.goto("http://127.0.0.1:8765/index.html"); await p.waitForFunction(() => !!window.__seek, { timeout: 600000 });
  await p.addStyleTag({ content: "html,body{width:1080px;height:1920px;margin:0;overflow:hidden}" });
  await p.evaluate(() => document.fonts.ready); await p.evaluate(() => { window.__seek(0.5); });
  const seg = outMp4.replace(/\.mp4$/, `_seg${i}.mp4`); const t0 = Date.now();
  const enc = spawn(ff, ["-v", "error", "-y", "-f", "image2pipe", "-framerate", String(FPS), "-c:v", "mjpeg", "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "13", "-pix_fmt", "yuv420p", seg], { stdio: ["pipe", "inherit", "inherit"] });
  for (let f = f0; f < f1; f++) {
    await p.evaluate(t => { window.__seek(Math.max(t, 0.001)); }, f / FPS);
    const buf = await p.screenshot({ type: "jpeg", quality: 95 });
    if (f % 150 === 0) fs.writeFileSync(path.join(stillsDir, `f${String(f).padStart(5, "0")}.jpg`), buf);
    if (!enc.stdin.write(buf)) await new Promise(r => enc.stdin.once("drain", r));
    if ((f - f0) % 60 === 0) { const el = (Date.now() - t0) / 1000, done = f - f0 + 1; console.log(`PROGRESS ${tag} ${done}/${f1 - f0} frames, ${el.toFixed(0)} s, ~${((f1 - f) * el / done / 60).toFixed(1)} min left (${gl})`); }
  }
  enc.stdin.end(); await new Promise(r => enc.on("close", r)); await b.close(); return seg;
}
const cuts = Array.from({ length: K + 1 }, (_, i) => Math.round(N * i / K));
const segs = await Promise.all(Array.from({ length: K }, (_, i) => worker(i, cuts[i], cuts[i + 1])));
const list = outMp4.replace(/\.mp4$/, "_segs.txt"); fs.writeFileSync(list, segs.map(s => `file '${s.replace(/\\/g, "/")}'`).join("\n"));
await new Promise(r => spawn(ff, ["-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", list, "-c", "copy", outMp4], { stdio: "inherit" }).on("close", r));
for (const s of segs) fs.unlinkSync(s);
console.log("DONE", outMp4, N, "frames"); srv.close();
